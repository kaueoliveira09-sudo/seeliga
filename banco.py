"""Conexão com o banco de dados SQLite."""
import sqlite3
from pathlib import Path

from flask import current_app, g

PASTA = Path(__file__).parent


def conectar():
    """Abre uma conexão por requisição e a reaproveita."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["BANCO"])
        g.db.row_factory = sqlite3.Row            # permite usar linha["nome"]
        g.db.execute("PRAGMA foreign_keys = ON")  # liga as chaves estrangeiras
    return g.db


def fechar(erro=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def consultar(sql, parametros=()):
    """SELECT que devolve várias linhas."""
    return conectar().execute(sql, parametros).fetchall()


def consultar_um(sql, parametros=()):
    """SELECT que devolve uma linha (ou None)."""
    return conectar().execute(sql, parametros).fetchone()


def executar(sql, parametros=()):
    """INSERT, UPDATE ou DELETE. Os '?' protegem contra SQL Injection."""
    db = conectar()
    with db:  # faz commit se der certo e rollback se der erro
        return db.execute(sql, parametros)


def criar_tabelas():
    conectar().executescript((PASTA / "schema.sql").read_text(encoding="utf-8"))
