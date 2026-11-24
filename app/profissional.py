"""Área da profissional. As páginas ficam em templates/profissional/."""

from flask import Blueprint

profissional = Blueprint("profissional", __name__, url_prefix="/profissional")


@profissional.route("/")
def inicio():
    return "Área da profissional: em construção."
