"""Funções de apoio que qualquer parte do sistema pode importar."""

from datetime import datetime

# Dias da semana na ordem do weekday() do Python: 0 = segunda ... 6 = domingo.
NOMES_DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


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
