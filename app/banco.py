"""Banco de dados SQLite do salão: conexão, criação das tabelas e dados fictícios."""

import os
import sqlite3

import click

CAMINHO_BANCO = os.path.join(os.path.dirname(__file__), "salao.db")

# Dias da semana como no weekday() do Python: 0 = segunda ... 6 = domingo.
SEGUNDA, TERCA, QUARTA, QUINTA, SEXTA, SABADO, DOMINGO = range(7)

TABELAS = """
CREATE TABLE profissionais (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    inicio_trabalho TEXT NOT NULL,
    fim_trabalho TEXT NOT NULL,
    inicio_almoco TEXT NOT NULL,
    fim_almoco TEXT NOT NULL,
    dia_folga INTEGER NOT NULL
);

CREATE TABLE servicos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    duracao_minutos INTEGER NOT NULL
);

CREATE TABLE profissional_servico (
    profissional_id INTEGER NOT NULL REFERENCES profissionais(id),
    servico_id INTEGER NOT NULL REFERENCES servicos(id),
    PRIMARY KEY (profissional_id, servico_id)
);

CREATE TABLE agendamentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profissional_id INTEGER NOT NULL REFERENCES profissionais(id),
    servico_id INTEGER NOT NULL REFERENCES servicos(id),
    nome_cliente TEXT NOT NULL,
    telefone_cliente TEXT,
    data TEXT NOT NULL,
    hora_inicio TEXT NOT NULL
);

CREATE TABLE dias_fechados (
    dia_semana INTEGER PRIMARY KEY
);
"""

# Intervalos em que a profissional não atende (por exemplo, ida ao médico).
# Fica separada das outras tabelas para poder ser criada também num banco
# que já existe, sem apagar os agendamentos.
TABELA_BLOQUEIOS = """
CREATE TABLE IF NOT EXISTS bloqueios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profissional_id INTEGER NOT NULL REFERENCES profissionais(id),
    data TEXT NOT NULL,
    hora_inicio TEXT NOT NULL,
    hora_fim TEXT NOT NULL
);
"""

# Dados fictícios.
SERVICOS = [
    ("Corte", 30),
    ("Escova", 45),
    ("Manicure", 40),
    ("Coloração", 120),
]

# nome, início, fim, início do almoço, fim do almoço, folga, serviços
PROFISSIONAIS = [
    ("Marlene", "09:00", "18:00", "12:00", "13:00", SEGUNDA, ["Corte", "Escova", "Coloração"]),
    ("Carla", "09:00", "18:00", "12:00", "13:00", QUARTA, ["Corte", "Escova", "Coloração"]),
    ("Ana", "10:00", "19:00", "13:00", "14:00", TERCA, ["Corte", "Escova"]),
    ("Bia", "08:00", "17:00", "12:00", "13:00", QUINTA, ["Manicure"]),
]

DIAS_FECHADOS = [DOMINGO]


def conectar():
    """Abre uma conexão com o banco. As linhas podem ser lidas pelo nome da coluna."""
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def recriar_banco():
    """Apaga todas as tabelas, cria de novo e cadastra os dados fictícios."""
    conexao = conectar()
    conexao.executescript("""
        DROP TABLE IF EXISTS bloqueios;
        DROP TABLE IF EXISTS agendamentos;
        DROP TABLE IF EXISTS profissional_servico;
        DROP TABLE IF EXISTS servicos;
        DROP TABLE IF EXISTS profissionais;
        DROP TABLE IF EXISTS dias_fechados;
    """)
    conexao.executescript(TABELAS)
    conexao.executescript(TABELA_BLOQUEIOS)

    id_do_servico = {}
    for nome, duracao in SERVICOS:
        cursor = conexao.execute(
            "INSERT INTO servicos (nome, duracao_minutos) VALUES (?, ?)",
            (nome, duracao),
        )
        id_do_servico[nome] = cursor.lastrowid

    for nome, inicio, fim, inicio_almoco, fim_almoco, folga, servicos in PROFISSIONAIS:
        cursor = conexao.execute(
            "INSERT INTO profissionais"
            " (nome, inicio_trabalho, fim_trabalho, inicio_almoco, fim_almoco, dia_folga)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (nome, inicio, fim, inicio_almoco, fim_almoco, folga),
        )
        id_profissional = cursor.lastrowid
        for servico in servicos:
            conexao.execute(
                "INSERT INTO profissional_servico (profissional_id, servico_id) VALUES (?, ?)",
                (id_profissional, id_do_servico[servico]),
            )

    for dia in DIAS_FECHADOS:
        conexao.execute("INSERT INTO dias_fechados (dia_semana) VALUES (?)", (dia,))

    conexao.commit()
    conexao.close()


def criar_banco_se_nao_existir():
    """Na primeira vez que a aplicação sobe, cria o banco. Depois disso só cria
    a tabela de bloqueios, se ela ainda não existir; o resto não é alterado."""
    if not os.path.exists(CAMINHO_BANCO):
        recriar_banco()
        return
    conexao = conectar()
    conexao.executescript(TABELA_BLOQUEIOS)
    conexao.close()


@click.command("iniciar-banco")
def comando_iniciar_banco():
    """Apaga e recria o banco com os dados fictícios (todos os agendamentos somem)."""
    recriar_banco()
    click.echo("Banco recriado com os dados fictícios.")
