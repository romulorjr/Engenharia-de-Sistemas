"""Ambiente do Alembic (#4). Só o modo online é suportado.

Com ``config.attributes["connection"]`` (``initialize_database``), usa a conexão
e a transação de quem chamou. Sem ela (CLI ``alembic``), abre o banco de
``MAQUINA_CAFE_DATABASE_URL``.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection

from maquina_cafe.persistence.database import create_engine_from, database_url_from_env
from maquina_cafe.persistence.models import Base

config = context.config


def run_migrations(connection: Connection) -> None:
    """Aplica as migrações na conexão; ``render_as_batch`` por causa do SQLite."""
    context.configure(connection=connection, target_metadata=Base.metadata, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise RuntimeError("Modo offline (--sql) não é suportado; aplique as migrações no banco.")
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

shared = config.attributes.get("connection")
if shared is not None:
    run_migrations(shared)
else:
    engine = create_engine_from(database_url_from_env())
    try:
        with engine.begin() as connection:
            run_migrations(connection)
    finally:
        engine.dispose()
