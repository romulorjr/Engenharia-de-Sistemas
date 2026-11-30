"""Inicialização do banco (#4): aplica as migrações pendentes.

A carga inicial está na migração ``0001``. O Alembic registra a versão aplicada
em ``alembic_version``, então inicializar de novo não altera nada.
"""

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine

SCRIPT_LOCATION = "maquina_cafe.persistence:migrations"


def alembic_config() -> Config:
    """Configuração do Alembic usada pela aplicação, sem arquivo ``.ini``."""
    config = Config()
    config.set_main_option("script_location", SCRIPT_LOCATION)
    return config


def initialize_database(engine: Engine) -> None:
    """Aplica as migrações pendentes numa única transação ``BEGIN IMMEDIATE``.

    Duas chamadas simultâneas sobre o mesmo arquivo se serializam no bloqueio
    de escrita; a segunda encontra a versão já aplicada.
    """
    config = alembic_config()
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
