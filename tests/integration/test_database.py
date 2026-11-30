"""ENG-PERSIST, EST01 (#4): conexão, inicialização idempotente e integridade.

SQLite em arquivo temporário (ADR 0006); o banco é lido com SQL direto. A unidade
de trabalho e a integração com ``create_app`` entram na parte 3 da #4.
"""

import sqlite3
import threading
from collections.abc import Iterator

import pytest
from alembic.script import ScriptDirectory
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from maquina_cafe.domain.stock import CAPACIDADES
from maquina_cafe.persistence.database import create_engine_from
from maquina_cafe.persistence.initialization import alembic_config, initialize_database

ESTOQUE_CHEIO = {item.value: quantidade for item, quantidade in CAPACIDADES.items()}


@pytest.fixture
def database_path(tmp_path) -> str:
    return str(tmp_path / "maquina_cafe_test.db")


@pytest.fixture
def engine(database_path) -> Iterator[Engine]:
    engine = create_engine_from(f"sqlite:///{database_path}")
    yield engine
    engine.dispose()


def read_state(engine: Engine) -> tuple[tuple, dict[str, int]]:
    with engine.connect() as connection:
        maquina = connection.execute(
            text("SELECT estado, credito_centavos, preparos_desde_limpeza FROM maquina")
        ).one()
        estoque = dict(connection.execute(text("SELECT item, quantidade FROM reservatorio")).all())
    return tuple(maquina), estoque


def test_initial_state_full_stock(engine):
    """Primeira inicialização: máquina PRONTA, crédito 0, contador 0, seis reservatórios cheios."""
    initialize_database(engine)
    assert read_state(engine) == (("PRONTA", 0, 0), ESTOQUE_CHEIO)


def test_initialization_idempotent(engine):
    """Inicializar de novo não devolve crédito nem estoque ao valor inicial."""
    initialize_database(engine)
    with engine.begin() as connection:
        connection.execute(text("UPDATE maquina SET credito_centavos = 150"))
        connection.execute(text("UPDATE reservatorio SET quantidade = 10 WHERE item = 'cafe'"))
    initialize_database(engine)
    assert read_state(engine) == (("PRONTA", 150, 0), {**ESTOQUE_CHEIO, "cafe": 10})


def test_restart_preserves_state(engine, database_path):
    """Um engine novo no mesmo arquivo lê os valores gravados antes do reinício."""
    initialize_database(engine)
    with engine.begin() as connection:
        connection.execute(text("UPDATE maquina SET estado = 'MANUTENCAO', credito_centavos = 75"))
    engine.dispose()
    restarted = create_engine_from(f"sqlite:///{database_path}")
    try:
        initialize_database(restarted)
        assert read_state(restarted) == (("MANUTENCAO", 75, 0), ESTOQUE_CHEIO)
    finally:
        restarted.dispose()


def test_concurrent_initialization(database_path):
    """Duas inicializações simultâneas no mesmo arquivo: sem erro, uma máquina, versão head."""
    barrier = threading.Barrier(2)
    errors: list[BaseException] = []

    def start() -> None:
        engine = create_engine_from(f"sqlite:///{database_path}")
        try:
            barrier.wait()
            initialize_database(engine)
        except BaseException as error:  # reportado pelo assert abaixo
            errors.append(error)
        finally:
            engine.dispose()

    threads = [threading.Thread(target=start) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    with sqlite3.connect(database_path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM maquina").fetchone() == (1,)
        versao = connection.execute("SELECT version_num FROM alembic_version").fetchall()
    head = ScriptDirectory.from_config(alembic_config()).get_current_head()
    assert versao == [(head,)]


def test_connection_enables_foreign_keys_and_lock_timeout(engine):
    """Toda conexão ativa chaves estrangeiras e espera 5 s por um bloqueio."""
    with engine.connect() as connection:
        assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
        assert connection.exec_driver_sql("PRAGMA busy_timeout").scalar() == 5000


def test_write_transaction_takes_lock_at_begin(engine, database_path):
    """Uma transação que só leu já reserva a escrita: outro ``BEGIN IMMEDIATE`` falha.

    Com ``BEGIN`` adiado ele conseguiria. Um ``INSERT`` em autocommit não prova nada:
    também seria bloqueado por um ``BEGIN`` adiado depois da leitura.
    """
    initialize_database(engine)
    with engine.begin() as connection:
        connection.execute(text("SELECT credito_centavos FROM maquina")).one()
        other = sqlite3.connect(database_path, timeout=0, isolation_level=None)
        try:
            with pytest.raises(sqlite3.OperationalError, match="database is locked"):
                other.execute("BEGIN IMMEDIATE")
        finally:
            other.close()


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE maquina SET credito_centavos = -1",
        "UPDATE maquina SET preparos_desde_limpeza = -1",
        "UPDATE maquina SET estado = 'DESLIGADA'",
        "UPDATE maquina SET estado = NULL",
        "INSERT INTO maquina VALUES (2, 'PRONTA', 0, 0)",
        "UPDATE reservatorio SET quantidade = -1 WHERE item = 'agua'",
        "INSERT INTO reservatorio VALUES ('mel', 10)",
    ],
)
def test_database_constraints(engine, statement):
    """O banco recusa valores impossíveis."""
    initialize_database(engine)
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(text(statement))


def test_business_limits_are_not_database_constraints(engine):
    """Crédito acima de R$ 50,00 e estoque acima da capacidade são regras do domínio."""
    initialize_database(engine)
    with engine.begin() as connection:
        connection.execute(text("UPDATE maquina SET credito_centavos = 5001"))
        connection.execute(text("UPDATE reservatorio SET quantidade = 2001 WHERE item = 'agua'"))
    assert read_state(engine) == (("PRONTA", 5001, 0), {**ESTOQUE_CHEIO, "agua": 2001})
