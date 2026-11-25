"""Agendamento feito pela cliente. As páginas ficam em templates/agendamento/.

Passos: serviço -> profissional -> dia e horário -> nome e telefone -> confirmado.
"""

from datetime import date, datetime, timedelta

from flask import Blueprint, abort, redirect, render_template, request, url_for

from app import banco

agendamento = Blueprint("agendamento", __name__, url_prefix="/agendamento")

INTERVALO_MINUTOS = 30  # os horários começam de 30 em 30 minutos
DIAS_A_FRENTE = 30      # a cliente pode agendar até 30 dias a partir de hoje

NOMES_DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


# ---------- Funções de apoio ----------

def para_minutos(hora):
    """Converte "09:30" em 570 (minutos desde a meia-noite)."""
    horas, minutos = hora.split(":")
    return int(horas) * 60 + int(minutos)


def para_hora(minutos):
    """Converte 570 em "09:30"."""
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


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


def ler_data(texto):
    """Converte "2026-11-24" em date. Devolve None se o texto for inválido."""
    try:
        return datetime.strptime(texto, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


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


def horarios_livres(conexao, profissional, servico, dia):
    """Horários em que o serviço inteiro cabe na agenda da profissional naquele dia.

    O serviço precisa caber dentro do expediente, não pode pegar o almoço
    e não pode se sobrepor a nenhum agendamento que ela já tem.
    """
    if dia not in dias_disponiveis(conexao, profissional):
        return []

    duracao = servico["duracao_minutos"]
    inicio_trabalho = para_minutos(profissional["inicio_trabalho"])
    fim_trabalho = para_minutos(profissional["fim_trabalho"])

    # Intervalos ocupados: o almoço e os agendamentos já marcados.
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

    # Se o dia é hoje, não mostra horários que já passaram.
    agora = datetime.now()
    minimo = inicio_trabalho
    if dia == agora.date():
        minimo = max(minimo, agora.hour * 60 + agora.minute + 1)

    livres = []
    inicio = inicio_trabalho
    while inicio + duracao <= fim_trabalho:
        fim = inicio + duracao
        livre = all(not se_sobrepoem(inicio, fim, oc_inicio, oc_fim) for oc_inicio, oc_fim in ocupados)
        if inicio >= minimo and livre:
            livres.append(para_hora(inicio))
        inicio += INTERVALO_MINUTOS
    return livres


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
    """Passo 3: a cliente escolhe o dia e depois um horário livre."""
    servico_id = request.args.get("servico", type=int)
    profissional_id = request.args.get("profissional", type=int)
    dia = ler_data(request.args.get("data"))

    conexao = banco.conectar()
    servico = buscar_servico(conexao, servico_id)
    profissional = buscar_profissional_do_servico(conexao, profissional_id, servico_id)
    dias = dias_disponiveis(conexao, profissional)
    horarios = horarios_livres(conexao, profissional, servico, dia) if dia else []
    conexao.close()

    return render_template(
        "agendamento/horarios.html",
        servico=servico,
        profissional=profissional,
        dias=dias,
        dia=dia,
        horarios=horarios,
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
    hora = dados.get("hora", "")

    conexao = banco.conectar()
    servico = buscar_servico(conexao, servico_id)
    profissional = buscar_profissional_do_servico(conexao, profissional_id, servico_id)
    if dia is None:
        conexao.close()
        abort(400)

    voltar_para_horarios = url_for(
        "agendamento.escolher_horario",
        servico=servico_id,
        profissional=profissional_id,
        data=dia.isoformat(),
        aviso="Esse horário não está mais disponível. Escolha outro, por favor.",
    )

    # Ao gravar, trava o banco para escrita até o fim: assim duas clientes
    # enviando ao mesmo tempo não conseguem passar as duas pela conferência abaixo.
    if request.method == "POST":
        conexao.execute("BEGIN IMMEDIATE")

    # Confere de novo: outra cliente pode ter pegado o horário enquanto esta escolhia.
    if hora not in horarios_livres(conexao, profissional, servico, dia):
        conexao.close()
        return redirect(voltar_para_horarios)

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
