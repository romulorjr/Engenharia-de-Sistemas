"""Conexão com o SQLite (#4, ADR 0002), pela receita do SQLAlchemy para pysqlite.

O driver deixa de emitir ``BEGIN`` e o SQLAlchemy emite ``BEGIN IMMEDIATE``: o bloqueio
de escrita vem na primeira instrução, e duas transações não gravam uma sobre a outra.
"""

from typing import Any

from sqlalchemy import Connection, Engine, create_engine, event

LOCK_TIMEOUT_SECONDS = 5


def create_engine_from(database_url: str) -> Engine:
    """Engine do SQLite com chaves estrangeiras e ``BEGIN IMMEDIATE``.

    Espera até ``LOCK_TIMEOUT_SECONDS`` por um bloqueio antes de falhar com
    "database is locked". Não abre conexão: a primeira abre quando for usada.
    """
    engine = create_engine(database_url, connect_args={"timeout": LOCK_TIMEOUT_SECONDS})
    event.listen(engine, "connect", _on_connect)
    event.listen(engine, "begin", _on_begin)
    return engine


def _on_connect(dbapi_connection: Any, _connection_record: object) -> None:
    dbapi_connection.isolation_level = None
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def _on_begin(connection: Connection) -> None:
    connection.exec_driver_sql("BEGIN IMMEDIATE")
