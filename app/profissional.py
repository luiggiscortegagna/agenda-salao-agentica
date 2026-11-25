"""Área da profissional. As páginas ficam em templates/profissional/.

A profissional escolhe o próprio nome, vê a agenda do dia e pode alterar
o horário de trabalho, o intervalo de almoço e o dia de folga.
"""

from datetime import date

from flask import Blueprint, abort, redirect, render_template, request, url_for

from app import banco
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
        "SELECT a.hora_inicio, a.nome_cliente, a.telefone_cliente,"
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
            "inicio": linha["hora_inicio"],
            "fim": para_hora(fim),
            "servico": linha["servico"],
            "cliente": linha["nome_cliente"],
            "telefone": linha["telefone_cliente"],
        })
    return atendimentos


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


def mostrar_painel(conexao, escolhida, dia, horarios, aviso=None, erro=None, conflitos=None):
    """Monta a página da profissional: agenda do dia e formulário de horários."""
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
        atendimentos=agenda_do_dia(conexao, escolhida["id"], dia),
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
    horarios = {
        "inicio_trabalho": escolhida["inicio_trabalho"],
        "fim_trabalho": escolhida["fim_trabalho"],
        "inicio_almoco": escolhida["inicio_almoco"],
        "fim_almoco": escolhida["fim_almoco"],
        "dia_folga": escolhida["dia_folga"],
    }
    pagina = mostrar_painel(conexao, escolhida, dia, horarios, aviso=request.args.get("aviso"))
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
