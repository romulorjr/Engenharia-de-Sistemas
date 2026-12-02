"""Inicialização do banco (#4): aplica as migrações pendentes.

A carga inicial está na migração ``0001``. O Alembic registra a versão aplicada
em ``alembic_version``, então inicializar de novo não altera nada.
"""

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine
from sqlalchemy.exc import OperationalError

SCRIPT_LOCATION = "maquina_cafe.persistence:migrations"


class DatabaseUnavailableError(RuntimeError):
    """O banco configurado não pôde ser aberto (a mensagem traz a URL, sem senha)."""


def alembic_config() -> Config:
    """Configuração do Alembic usada pela aplicação, sem arquivo ``.ini``."""
    config = Config()
    config.set_main_option("script_location", SCRIPT_LOCATION)
    return config


def initialize_database(engine: Engine) -> None:
    """Aplica as migrações pendentes numa única transação ``BEGIN IMMEDIATE``.

    Duas chamadas simultâneas sobre o mesmo arquivo se serializam no bloqueio
    de escrita; a segunda encontra a versão já aplicada. Levanta
    ``DatabaseUnavailableError`` se o banco não abrir.
    """
    try:
        connection = engine.connect()
    except OperationalError as error:
        url = engine.url.render_as_string(hide_password=True)
        mensagem = f"Não foi possível abrir o banco {url}: {error.orig}"
        raise DatabaseUnavailableError(mensagem) from error
    config = alembic_config()
    with connection, connection.begin():
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
