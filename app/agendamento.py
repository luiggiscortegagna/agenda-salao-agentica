"""Agendamento feito pela cliente. As páginas ficam em templates/agendamento/."""

from flask import Blueprint

agendamento = Blueprint("agendamento", __name__, url_prefix="/agendamento")


@agendamento.route("/")
def inicio():
    return "Agendamento: em construção."
