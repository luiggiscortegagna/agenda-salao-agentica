"""Cria a aplicação Flask da agenda do salão."""

from flask import Flask, render_template

from app import banco
from app.agendamento import agendamento
from app.profissional import profissional


def create_app():
    aplicacao = Flask(__name__)

    banco.criar_banco_se_nao_existir()
    aplicacao.cli.add_command(banco.comando_iniciar_banco)

    aplicacao.register_blueprint(agendamento)
    aplicacao.register_blueprint(profissional)

    @aplicacao.route("/")
    def inicio():
        return render_template("inicio.html")

    return aplicacao
