"""Área da profissional. As páginas ficam em templates/profissional/.

A profissional escolhe o próprio nome, vê a agenda do dia, pode cancelar
um atendimento, bloquear um intervalo de horário num dia (por exemplo, para
ir ao médico) e alterar o horário de trabalho, o intervalo de almoço e o dia de folga.
"""

from datetime import date

from flask import Blueprint, abort, redirect, render_template, request, url_for

from app import banco
from app.agendamento import PASSO_MINUTOS
from app.util import NOMES_DIAS, ler_data, ler_hora, para_hora, para_minutos

profissional = Blueprint("profissional", __name__, url_prefix="/profissional")


# ---------- Funções de apoio ----------

def buscar_profissional(conexao, profissional_id):
    encontrada = conexao.execute(
        "SELECT * FROM profissionais WHERE id = ?", (profissional_id,)
    ).fetchone()
    if encontrada is None:
        abort(404)
    return encontrada


def dias_fechados(conexao):
    """Dias da semana em que o salão não abre (0 = segunda ... 6 = domingo)."""
    return [linha["dia_semana"] for linha in conexao.execute("SELECT dia_semana FROM dias_fechados")]


def agenda_do_dia(conexao, profissional_id, dia):
    """Atendimentos da profissional naquele dia, em ordem de horário."""
    linhas = conexao.execute(
        "SELECT a.id, a.hora_inicio, a.nome_cliente, a.telefone_cliente,"
        " s.nome AS servico, s.duracao_minutos"
        " FROM agendamentos a JOIN servicos s ON s.id = a.servico_id"
        " WHERE a.profissional_id = ? AND a.data = ?"
        " ORDER BY a.hora_inicio",
        (profissional_id, dia.isoformat()),
    ).fetchall()
    atendimentos = []
    for linha in linhas:
        fim = para_minutos(linha["hora_inicio"]) + linha["duracao_minutos"]
        atendimentos.append({
            "id": linha["id"],
            "inicio": linha["hora_inicio"],
            "fim": para_hora(fim),
            "servico": linha["servico"],
            "cliente": linha["nome_cliente"],
            "telefone": linha["telefone_cliente"],
        })
    return atendimentos


def bloqueios_do_dia(conexao, profissional_id, dia):
    """Intervalos que a profissional bloqueou naquele dia, em ordem de horário."""
    return conexao.execute(
        "SELECT * FROM bloqueios WHERE profissional_id = ? AND data = ? ORDER BY hora_inicio",
        (profissional_id, dia.isoformat()),
    ).fetchall()


def conferir_bloqueio(conexao, escolhida, dia, inicio, fim):
    """Confere se o intervalo a bloquear faz sentido. Devolve a mensagem de erro ou None."""
    if dia is None or inicio is None or fim is None:
        return "Preencha o dia e os horários no formato 09:30."
    if inicio % PASSO_MINUTOS != 0 or fim % PASSO_MINUTOS != 0:
        return f"Use horários de {PASSO_MINUTOS} em {PASSO_MINUTOS} minutos (por exemplo, 15:40)."
    if inicio >= fim:
        return "O início do bloqueio precisa ser antes do fim."
    if dia < date.today():
        return "Não é possível bloquear um dia que já passou."
    if dia.weekday() in dias_fechados(conexao):
        return "O salão não abre nesse dia."
    if dia.weekday() == escolhida["dia_folga"]:
        return "Esse é o seu dia de folga."
    if inicio < para_minutos(escolhida["inicio_trabalho"]) or fim > para_minutos(escolhida["fim_trabalho"]):
        return "O bloqueio precisa ficar dentro do seu expediente."
    return None


def atendimentos_no_intervalo(conexao, profissional_id, dia, inicio, fim):
    """Atendimentos do dia que se sobrepõem ao intervalo (início e fim em minutos)."""
    return [
        atendimento
        for atendimento in agenda_do_dia(conexao, profissional_id, dia)
        if para_minutos(atendimento["inicio"]) < fim and inicio < para_minutos(atendimento["fim"])
    ]


def conferir_horarios(novos, fechados):
    """Confere se os horários digitados fazem sentido. Devolve a mensagem de erro ou None."""
    inicio = novos["inicio_trabalho"]
    fim = novos["fim_trabalho"]
    inicio_almoco = novos["inicio_almoco"]
    fim_almoco = novos["fim_almoco"]
    if None in (inicio, fim, inicio_almoco, fim_almoco):
        return "Preencha todos os horários no formato 09:30."
    if inicio >= fim:
        return "O início do expediente precisa ser antes do fim."
    if inicio_almoco >= fim_almoco:
        return "O início do almoço precisa ser antes do fim do almoço."
    if inicio_almoco < inicio or fim_almoco > fim:
        return "O almoço precisa ficar dentro do expediente."
    if novos["dia_folga"] not in range(7) or novos["dia_folga"] in fechados:
        return "Escolha um dia de folga em que o salão abre."
    return None


def agendamentos_em_conflito(conexao, profissional_id, novos):
    """Agendamentos de hoje em diante que ficariam de fora com os novos horários:
    no dia de folga, fora do expediente ou durante o almoço."""
    linhas = conexao.execute(
        "SELECT a.data, a.hora_inicio, a.nome_cliente, s.nome AS servico, s.duracao_minutos"
        " FROM agendamentos a JOIN servicos s ON s.id = a.servico_id"
        " WHERE a.profissional_id = ? AND a.data >= ?"
        " ORDER BY a.data, a.hora_inicio",
        (profissional_id, date.today().isoformat()),
    ).fetchall()
    conflitos = []
    for linha in linhas:
        dia = ler_data(linha["data"])
        inicio = para_minutos(linha["hora_inicio"])
        fim = inicio + linha["duracao_minutos"]
        na_folga = dia.weekday() == novos["dia_folga"]
        fora_do_expediente = inicio < novos["inicio_trabalho"] or fim > novos["fim_trabalho"]
        no_almoco = inicio < novos["fim_almoco"] and novos["inicio_almoco"] < fim
        if na_folga or fora_do_expediente or no_almoco:
            conflitos.append({
                "dia": dia,
                "inicio": linha["hora_inicio"],
                "fim": para_hora(fim),
                "servico": linha["servico"],
                "cliente": linha["nome_cliente"],
            })
    return conflitos


def horarios_atuais(escolhida):
    """Horários gravados da profissional, para preencher o formulário "Meus horários"."""
    return {
        "inicio_trabalho": escolhida["inicio_trabalho"],
        "fim_trabalho": escolhida["fim_trabalho"],
        "inicio_almoco": escolhida["inicio_almoco"],
        "fim_almoco": escolhida["fim_almoco"],
        "dia_folga": escolhida["dia_folga"],
    }


def mostrar_painel(conexao, escolhida, dia, horarios, aviso=None, erro=None, conflitos=None,
                   bloqueio=None, erro_bloqueio=None, conflitos_bloqueio=None):
    """Monta a página da profissional: agenda do dia, formulário de bloqueio e de horários."""
    fechados = dias_fechados(conexao)
    if dia.weekday() in fechados:
        situacao_do_dia = "O salão não abre nesse dia."
    elif dia.weekday() == escolhida["dia_folga"]:
        situacao_do_dia = "Esse é o seu dia de folga."
    else:
        situacao_do_dia = None
    return render_template(
        "profissional/painel.html",
        profissional=escolhida,
        dia=dia,
        hoje=date.today(),
        atendimentos=agenda_do_dia(conexao, escolhida["id"], dia),
        bloqueios=bloqueios_do_dia(conexao, escolhida["id"], dia),
        bloqueio=bloqueio or {"data": dia.isoformat(), "inicio": "", "fim": ""},
        erro_bloqueio=erro_bloqueio,
        conflitos_bloqueio=conflitos_bloqueio or [],
        situacao_do_dia=situacao_do_dia,
        horarios=horarios,
        dias_de_folga=[numero for numero in range(7) if numero not in fechados],
        nomes_dias=NOMES_DIAS,
        aviso=aviso,
        erro=erro,
        conflitos=conflitos or [],
    )


# ---------- Páginas ----------

@profissional.route("/")
def inicio():
    """A profissional escolhe o próprio nome."""
    conexao = banco.conectar()
    profissionais = conexao.execute("SELECT * FROM profissionais ORDER BY nome").fetchall()
    conexao.close()
    return render_template("profissional/escolher.html", profissionais=profissionais)


@profissional.route("/<int:profissional_id>")
def painel(profissional_id):
    """Agenda do dia (hoje, se nenhum dia for escolhido) e horários da profissional."""
    dia = ler_data(request.args.get("data")) or date.today()
    conexao = banco.conectar()
    escolhida = buscar_profissional(conexao, profissional_id)
    pagina = mostrar_painel(conexao, escolhida, dia, horarios_atuais(escolhida),
                            aviso=request.args.get("aviso"))
    conexao.close()
    return pagina


@profissional.route("/<int:profissional_id>/horarios", methods=["POST"])
def alterar_horarios(profissional_id):
    """Salva o novo horário de trabalho, almoço e folga, se nenhum agendamento ficar de fora."""
    campos = ["inicio_trabalho", "fim_trabalho", "inicio_almoco", "fim_almoco"]
    novos = {campo: ler_hora(request.form.get(campo)) for campo in campos}
    novos["dia_folga"] = request.form.get("dia_folga", type=int)

    # O que foi digitado volta para o formulário se algo der errado.
    digitados = {campo: request.form.get(campo, "") for campo in campos}
    digitados["dia_folga"] = novos["dia_folga"]

    conexao = banco.conectar()
    escolhida = buscar_profissional(conexao, profissional_id)

    # Trava o banco para escrita até o fim: assim nenhuma cliente consegue
    # marcar um horário entre a conferência abaixo e a gravação.
    conexao.execute("BEGIN IMMEDIATE")

    erro = conferir_horarios(novos, dias_fechados(conexao))
    conflitos = []
    if erro is None:
        conflitos = agendamentos_em_conflito(conexao, profissional_id, novos)
        if conflitos:
            erro = ("Nada foi salvo: estes agendamentos ficariam fora do novo horário."
                    " Resolva-os primeiro.")

    if erro:
        pagina = mostrar_painel(conexao, escolhida, date.today(), digitados,
                                erro=erro, conflitos=conflitos)
        conexao.close()
        return pagina

    conexao.execute(
        "UPDATE profissionais SET inicio_trabalho = ?, fim_trabalho = ?,"
        " inicio_almoco = ?, fim_almoco = ?, dia_folga = ? WHERE id = ?",
        (
            para_hora(novos["inicio_trabalho"]),
            para_hora(novos["fim_trabalho"]),
            para_hora(novos["inicio_almoco"]),
            para_hora(novos["fim_almoco"]),
            novos["dia_folga"],
            profissional_id,
        ),
    )
    conexao.commit()
    conexao.close()
    return redirect(url_for("profissional.painel", profissional_id=profissional_id,
                            aviso="Horários salvos."))


@profissional.route("/<int:profissional_id>/cancelar/<int:agendamento_id>", methods=["POST"])
def cancelar_atendimento(profissional_id, agendamento_id):
    """Cancela um atendimento da profissional. O horário volta a ficar livre para as clientes."""
    conexao = banco.conectar()
    buscar_profissional(conexao, profissional_id)
    atendimento = conexao.execute(
        "SELECT * FROM agendamentos WHERE id = ? AND profissional_id = ?",
        (agendamento_id, profissional_id),
    ).fetchone()
    if atendimento is None:
        conexao.close()
        abort(404)

    if ler_data(atendimento["data"]) < date.today():
        aviso = "Não é possível cancelar um atendimento que já passou."
    else:
        conexao.execute("DELETE FROM agendamentos WHERE id = ?", (agendamento_id,))
        conexao.commit()
        aviso = (f"Atendimento de {atendimento['nome_cliente']} às {atendimento['hora_inicio']}"
                 " cancelado. O horário ficou livre.")
    conexao.close()
    return redirect(url_for("profissional.painel", profissional_id=profissional_id,
                            data=atendimento["data"], aviso=aviso))


@profissional.route("/<int:profissional_id>/bloquear", methods=["POST"])
def bloquear(profissional_id):
    """Bloqueia um intervalo num dia, se nenhum atendimento estiver marcado nele."""
    dia = ler_data(request.form.get("data"))
    inicio = ler_hora(request.form.get("inicio"))
    fim = ler_hora(request.form.get("fim"))

    # O que foi digitado volta para o formulário se algo der errado.
    digitado = {
        "data": request.form.get("data", ""),
        "inicio": request.form.get("inicio", ""),
        "fim": request.form.get("fim", ""),
    }

    conexao = banco.conectar()
    escolhida = buscar_profissional(conexao, profissional_id)

    # Trava o banco para escrita até o fim: assim nenhuma cliente consegue
    # marcar um horário entre a conferência abaixo e a gravação.
    conexao.execute("BEGIN IMMEDIATE")

    erro = conferir_bloqueio(conexao, escolhida, dia, inicio, fim)
    conflitos = []
    if erro is None:
        conflitos = atendimentos_no_intervalo(conexao, profissional_id, dia, inicio, fim)
        if conflitos:
            erro = ("Nada foi bloqueado: estes atendimentos estão marcados nesse intervalo."
                    " Cancele-os primeiro, se for o caso.")

    if erro:
        pagina = mostrar_painel(conexao, escolhida, dia or date.today(), horarios_atuais(escolhida),
                                bloqueio=digitado, erro_bloqueio=erro, conflitos_bloqueio=conflitos)
        conexao.close()
        return pagina

    conexao.execute(
        "INSERT INTO bloqueios (profissional_id, data, hora_inicio, hora_fim) VALUES (?, ?, ?, ?)",
        (profissional_id, dia.isoformat(), para_hora(inicio), para_hora(fim)),
    )
    conexao.commit()
    conexao.close()
    return redirect(url_for("profissional.painel", profissional_id=profissional_id,
                            data=dia.isoformat(),
                            aviso=f"Horário de {para_hora(inicio)} às {para_hora(fim)} bloqueado."))


@profissional.route("/<int:profissional_id>/desbloquear/<int:bloqueio_id>", methods=["POST"])
def desbloquear(profissional_id, bloqueio_id):
    """Remove um bloqueio. O intervalo volta a ficar livre para as clientes."""
    conexao = banco.conectar()
    buscar_profissional(conexao, profissional_id)
    bloqueio = conexao.execute(
        "SELECT * FROM bloqueios WHERE id = ? AND profissional_id = ?",
        (bloqueio_id, profissional_id),
    ).fetchone()
    if bloqueio is None:
        conexao.close()
        abort(404)
    conexao.execute("DELETE FROM bloqueios WHERE id = ?", (bloqueio_id,))
    conexao.commit()
    conexao.close()
    return redirect(url_for("profissional.painel", profissional_id=profissional_id,
                            data=bloqueio["data"],
                            aviso=f"Bloqueio de {bloqueio['hora_inicio']} às {bloqueio['hora_fim']} removido."))
