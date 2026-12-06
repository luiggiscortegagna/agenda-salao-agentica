"""Agendamento feito pela cliente. As páginas ficam em templates/agendamento/.

Passos: serviço -> profissional -> dia e horário -> nome e telefone -> confirmado.
"""

from datetime import date, datetime, timedelta

from flask import Blueprint, abort, redirect, render_template, request, url_for

from app import banco

agendamento = Blueprint("agendamento", __name__, url_prefix="/agendamento")

INTERVALO_LISTA = 30  # a lista sugere horários de 30 em 30 minutos
PASSO_MINUTOS = 5     # a cliente pode digitar horários de 5 em 5 minutos (15:40 sim, 15:42 não)
DIAS_A_FRENTE = 30    # a cliente pode agendar até 30 dias a partir de hoje

NOMES_DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


# ---------- Funções de apoio ----------

def para_minutos(hora):
    """Converte "09:30" em 570 (minutos desde a meia-noite)."""
    horas, minutos = hora.split(":")
    return int(horas) * 60 + int(minutos)


def para_hora(minutos):
    """Converte 570 em "09:30"."""
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def ler_hora(texto):
    """Converte o horário digitado ("15:40") em minutos. Devolve None se for inválido."""
    try:
        return para_minutos(datetime.strptime(texto, "%H:%M").strftime("%H:%M"))
    except (TypeError, ValueError):
        return None


def ler_data(texto):
    """Converte "2026-11-24" em date. Devolve None se o texto for inválido."""
    try:
        return datetime.strptime(texto, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def se_sobrepoem(inicio_a, fim_a, inicio_b, fim_b):
    """Dois intervalos se sobrepõem quando um começa antes de o outro terminar."""
    return inicio_a < fim_b and inicio_b < fim_a


def buscar_servico(conexao, servico_id):
    servico = conexao.execute(
        "SELECT * FROM servicos WHERE id = ?", (servico_id,)
    ).fetchone()
    if servico is None:
        abort(404)
    return servico


def buscar_profissional_do_servico(conexao, profissional_id, servico_id):
    """Busca a profissional, mas só se ela fizer o serviço escolhido."""
    profissional = conexao.execute(
        "SELECT p.* FROM profissionais p"
        " JOIN profissional_servico ps ON ps.profissional_id = p.id"
        " WHERE p.id = ? AND ps.servico_id = ?",
        (profissional_id, servico_id),
    ).fetchone()
    if profissional is None:
        abort(404)
    return profissional


# ---------- Regras da agenda ----------

def dias_disponiveis(conexao, profissional):
    """Próximos dias em que a profissional trabalha e o salão está aberto."""
    fechados = [linha["dia_semana"] for linha in conexao.execute("SELECT dia_semana FROM dias_fechados")]
    hoje = date.today()
    dias = []
    for i in range(DIAS_A_FRENTE + 1):
        dia = hoje + timedelta(days=i)
        if dia.weekday() in fechados or dia.weekday() == profissional["dia_folga"]:
            continue
        dias.append(dia)
    return dias


def intervalos_ocupados(conexao, profissional, dia):
    """Intervalos (início, fim) em minutos em que a profissional não pode atender:
    o almoço, os agendamentos já marcados e os horários que ela bloqueou naquele dia, em ordem."""
    ocupados = [(para_minutos(profissional["inicio_almoco"]), para_minutos(profissional["fim_almoco"]))]
    agendados = conexao.execute(
        "SELECT a.hora_inicio, s.duracao_minutos FROM agendamentos a"
        " JOIN servicos s ON s.id = a.servico_id"
        " WHERE a.profissional_id = ? AND a.data = ?",
        (profissional["id"], dia.isoformat()),
    ).fetchall()
    for agendado in agendados:
        inicio = para_minutos(agendado["hora_inicio"])
        ocupados.append((inicio, inicio + agendado["duracao_minutos"]))
    bloqueios = conexao.execute(
        "SELECT hora_inicio, hora_fim FROM bloqueios WHERE profissional_id = ? AND data = ?",
        (profissional["id"], dia.isoformat()),
    ).fetchall()
    for bloqueio in bloqueios:
        ocupados.append((para_minutos(bloqueio["hora_inicio"]), para_minutos(bloqueio["hora_fim"])))
    return sorted(ocupados)


def primeiro_inicio_possivel(profissional, dia):
    """Início do expediente. Se o dia é hoje, o próximo múltiplo de 5 minutos depois de agora."""
    inicio = para_minutos(profissional["inicio_trabalho"])
    agora = datetime.now()
    if dia == agora.date():
        depois_de_agora = agora.hour * 60 + agora.minute + 1
        arredondado = -(-depois_de_agora // PASSO_MINUTOS) * PASSO_MINUTOS  # arredonda para cima
        inicio = max(inicio, arredondado)
    return inicio


def cabe_no_horario(conexao, profissional, servico, dia, inicio):
    """Diz se o serviço inteiro pode começar nesse horário (em minutos) naquele dia.

    É a regra principal: o serviço precisa caber no expediente, não pode pegar
    o almoço e não pode se sobrepor a nenhum agendamento da profissional.
    """
    if dia not in dias_disponiveis(conexao, profissional):
        return False
    fim = inicio + servico["duracao_minutos"]
    if inicio < primeiro_inicio_possivel(profissional, dia):
        return False
    if fim > para_minutos(profissional["fim_trabalho"]):
        return False
    for ocupado_inicio, ocupado_fim in intervalos_ocupados(conexao, profissional, dia):
        if se_sobrepoem(inicio, fim, ocupado_inicio, ocupado_fim):
            return False
    return True


def horarios_livres(conexao, profissional, servico, dia):
    """Horários sugeridos na lista: de 30 em 30 minutos e também logo depois
    de cada intervalo ocupado (fim do almoço e fim de cada atendimento),
    para a profissional não ficar parada esperando o próximo horário redondo."""
    candidatos = set(range(
        para_minutos(profissional["inicio_trabalho"]),
        para_minutos(profissional["fim_trabalho"]),
        INTERVALO_LISTA,
    ))
    for _, ocupado_fim in intervalos_ocupados(conexao, profissional, dia):
        candidatos.add(ocupado_fim)

    return [
        para_hora(inicio)
        for inicio in sorted(candidatos)
        if cabe_no_horario(conexao, profissional, servico, dia, inicio)
    ]


def periodos_livres(conexao, profissional, dia):
    """Períodos do dia em que a profissional está livre, como [("09:00", "12:00"), ...]."""
    if dia not in dias_disponiveis(conexao, profissional):
        return []
    fim_trabalho = para_minutos(profissional["fim_trabalho"])
    atual = primeiro_inicio_possivel(profissional, dia)
    periodos = []
    for ocupado_inicio, ocupado_fim in intervalos_ocupados(conexao, profissional, dia):
        if ocupado_inicio > atual:
            periodos.append((atual, min(ocupado_inicio, fim_trabalho)))
        atual = max(atual, ocupado_fim)
    if atual < fim_trabalho:
        periodos.append((atual, fim_trabalho))
    return [(para_hora(inicio), para_hora(fim)) for inicio, fim in periodos if inicio < fim]


# ---------- Páginas ----------

@agendamento.route("/")
def inicio():
    """Passo 1: a cliente escolhe o serviço."""
    conexao = banco.conectar()
    servicos = conexao.execute("SELECT * FROM servicos ORDER BY nome").fetchall()
    conexao.close()
    return render_template("agendamento/servicos.html", servicos=servicos)


@agendamento.route("/profissional")
def escolher_profissional():
    """Passo 2: a cliente escolhe uma profissional que faz o serviço."""
    servico_id = request.args.get("servico", type=int)
    conexao = banco.conectar()
    servico = buscar_servico(conexao, servico_id)
    profissionais = conexao.execute(
        "SELECT p.* FROM profissionais p"
        " JOIN profissional_servico ps ON ps.profissional_id = p.id"
        " WHERE ps.servico_id = ? ORDER BY p.nome",
        (servico_id,),
    ).fetchall()
    conexao.close()
    return render_template(
        "agendamento/profissionais.html", servico=servico, profissionais=profissionais
    )


@agendamento.route("/horario")
def escolher_horario():
    """Passo 3: a cliente escolhe o dia e depois um horário da lista ou digita outro."""
    servico_id = request.args.get("servico", type=int)
    profissional_id = request.args.get("profissional", type=int)
    dia = ler_data(request.args.get("data"))

    conexao = banco.conectar()
    servico = buscar_servico(conexao, servico_id)
    profissional = buscar_profissional_do_servico(conexao, profissional_id, servico_id)
    dias = dias_disponiveis(conexao, profissional)
    horarios = horarios_livres(conexao, profissional, servico, dia) if dia else []
    periodos = periodos_livres(conexao, profissional, dia) if dia else []
    conexao.close()

    return render_template(
        "agendamento/horarios.html",
        servico=servico,
        profissional=profissional,
        dias=dias,
        dia=dia,
        horarios=horarios,
        periodos=periodos,
        passo_minutos=PASSO_MINUTOS,
        nomes_dias=NOMES_DIAS,
        aviso=request.args.get("aviso"),
    )


@agendamento.route("/confirmar", methods=["GET", "POST"])
def confirmar():
    """Passo 4: a cliente informa nome e telefone (opcional) e o agendamento é gravado."""
    dados = request.form if request.method == "POST" else request.args
    servico_id = dados.get("servico", type=int)
    profissional_id = dados.get("profissional", type=int)
    dia = ler_data(dados.get("data"))
    inicio = ler_hora(dados.get("hora"))

    conexao = banco.conectar()
    servico = buscar_servico(conexao, servico_id)
    profissional = buscar_profissional_do_servico(conexao, profissional_id, servico_id)
    if dia is None:
        conexao.close()
        abort(400)

    def voltar_para_horarios(aviso):
        conexao.close()
        return redirect(url_for(
            "agendamento.escolher_horario",
            servico=servico_id,
            profissional=profissional_id,
            data=dia.isoformat(),
            aviso=aviso,
        ))

    if inicio is None or inicio % PASSO_MINUTOS != 0:
        return voltar_para_horarios(
            f"Digite um horário de {PASSO_MINUTOS} em {PASSO_MINUTOS} minutos (por exemplo, 15:40)."
        )
    hora = para_hora(inicio)

    # Ao gravar, trava o banco para escrita até o fim: assim duas clientes
    # enviando ao mesmo tempo não conseguem passar as duas pela conferência abaixo.
    if request.method == "POST":
        conexao.execute("BEGIN IMMEDIATE")

    # Confere sempre: o horário pode ter sido digitado, ou outra cliente
    # pode ter pegado o horário enquanto esta escolhia.
    if not cabe_no_horario(conexao, profissional, servico, dia, inicio):
        if request.method == "POST":
            return voltar_para_horarios("Esse horário não está mais disponível. Escolha outro, por favor.")
        return voltar_para_horarios(
            f"{servico['nome']} leva {servico['duracao_minutos']} minutos e não cabe às {hora}"
            f" na agenda de {profissional['nome']}. Veja os períodos livres e escolha outro horário."
        )

    erro = None
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        telefone = request.form.get("telefone", "").strip()
        if not nome:
            erro = "Informe o seu nome."
        else:
            conexao.execute(
                "INSERT INTO agendamentos"
                " (profissional_id, servico_id, nome_cliente, telefone_cliente, data, hora_inicio)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (profissional_id, servico_id, nome, telefone or None, dia.isoformat(), hora),
            )
            conexao.commit()
            conexao.close()
            return render_template(
                "agendamento/sucesso.html",
                servico=servico,
                profissional=profissional,
                dia=dia,
                hora=hora,
                nome=nome,
            )

    conexao.close()
    return render_template(
        "agendamento/confirmar.html",
        servico=servico,
        profissional=profissional,
        dia=dia,
        hora=hora,
        erro=erro,
        nome=request.form.get("nome", ""),
        telefone=request.form.get("telefone", ""),
    )
