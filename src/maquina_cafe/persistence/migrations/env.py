"""Ambiente do Alembic (#4).

Usa a conexão e a transação de quem chamou (``config.attributes["connection"]``,
preenchido por ``initialize_database``). A CLI ``alembic`` entra na parte 2 da #4.
"""

from alembic import context

connection = context.config.attributes.get("connection")
if context.is_offline_mode() or connection is None:
    raise RuntimeError("Migrações só pela inicialização do banco (initialize_database).")

context.configure(connection=connection, target_metadata=None, render_as_batch=True)
with context.begin_transaction():
    context.run_migrations()
