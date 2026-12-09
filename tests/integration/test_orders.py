"""RN02 a RN05, ADR 0002 (#9): migração 0003 e repository dos pedidos."""

import sqlite3
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime, timedelta, timezone

import pytest
from alembic import command

from maquina_cafe.domain.order import Pedido, StatusPedido
from maquina_cafe.persistence.database import create_engine_from
from maquina_cafe.persistence.initialization import alembic_config
from maquina_cafe.persistence.orders import do_banco, para_banco
from maquina_cafe.persistence.runtime import Database

AGORA = datetime(2026, 11, 30, 17, 0, tzinfo=UTC)
NOVO = Pedido(None, 4, 2, 650, StatusPedido.EM_PREPARO, AGORA, AGORA + timedelta(seconds=12))
INSERT = (
    "INSERT INTO pedido (produto_id, acucar, preco_centavos, status, criado_em, previsao_termino,"
    " concluido_em, cancelado_em) VALUES ({}, {}, {}, '{}', '2026-11-30 17:00:00',"
    " '2026-11-30 17:00:12', {}, NULL)"
)


@pytest.fixture
def database_path(tmp_path) -> str:
    return str(tmp_path / "pedidos.db")


@pytest.fixture
def database(database_path) -> Iterator[Database]:
    banco = Database(f"sqlite:///{database_path}")
    banco.initialize()
    yield banco
    banco.dispose()


@pytest.mark.parametrize(
    "statement",
    [
        INSERT.format(4, 4, 650, "EM_PREPARO", "NULL"),
        INSERT.format(4, 0, 0, "EM_PREPARO", "NULL"),
        INSERT.format(4, 0, 650, "PRONTO", "NULL"),
        INSERT.format(9, 0, 650, "EM_PREPARO", "NULL"),
        INSERT.format(4, 0, 650, "CONCLUIDO", "NULL"),
        INSERT.format(4, 0, 650, "EM_PREPARO", "'2026-11-30 17:00:12'"),
    ],
)
def test_order_migration_constraints(database_path, database, statement):
    """Açúcar 4, preço 0, status inválido, produto 9, CONCLUIDO sem instante, EM_PREPARO com."""
    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys=ON")
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(statement)


def test_only_one_order_in_preparation(database_path, database):
    """Índice único parcial: um segundo EM_PREPARO é recusado; concluídos não contam."""
    with sqlite3.connect(database_path) as connection:
        connection.execute(INSERT.format(1, 0, 400, "CONCLUIDO", "'2026-11-30 17:00:05'"))
        connection.execute(INSERT.format(1, 0, 400, "CONCLUIDO", "'2026-11-30 17:00:05'"))
        connection.execute(INSERT.format(4, 0, 650, "EM_PREPARO", "NULL"))
        with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
            connection.execute(INSERT.format(5, 0, 700, "EM_PREPARO", "NULL"))


def test_order_migration_downgrade(database_path, database):
    engine = create_engine_from(f"sqlite:///{database_path}")
    config = alembic_config()
    try:
        for passo, revisao in [(command.downgrade, "0002"), (command.upgrade, "head")]:
            with engine.begin() as connection:
                config.attributes["connection"] = connection
                passo(config, revisao)
                nomes = set(connection.exec_driver_sql("SELECT name FROM sqlite_master").scalars())
            assert ("pedido" in nomes) is (revisao == "head")
            assert "preco" in nomes
    finally:
        engine.dispose()


def test_order_repository_roundtrip(database):
    """add devolve id 1; get, get_em_preparo e save preservam campos, com instantes em UTC."""
    with database.unit_of_work() as uow:
        gravado = uow.pedidos.add(NOVO)
    assert gravado.id == 1
    with database.unit_of_work() as uow:
        assert uow.pedidos.get(1) == gravado
        assert uow.pedidos.get_em_preparo() == gravado
        assert uow.pedidos.get(2) is None
        uow.pedidos.save(gravado.concluir())
    with database.unit_of_work() as uow:
        concluido = uow.pedidos.get(1)
        assert concluido.status is StatusPedido.CONCLUIDO
        assert concluido.concluido_em == AGORA + timedelta(seconds=12)
        assert concluido.concluido_em.tzinfo is UTC
        assert uow.pedidos.get_em_preparo() is None


def test_order_ids_are_not_reused(database_path, database):
    """AUTOINCREMENT: o id do último pedido apagado não volta a ser usado."""
    with database.unit_of_work() as uow:
        assert uow.pedidos.add(NOVO).id == 1
    with sqlite3.connect(database_path) as connection:
        connection.execute("DELETE FROM pedido")
    with database.unit_of_work() as uow:
        assert uow.pedidos.add(NOVO).id == 2


def test_order_repository_rejects_naive_and_unsaved(database):
    with database.unit_of_work() as uow:
        with pytest.raises(ValueError, match="fuso"):
            uow.pedidos.add(replace(NOVO, criado_em=AGORA.replace(tzinfo=None)))
        with pytest.raises(ValueError, match="não gravado"):
            uow.pedidos.save(NOVO)
        with pytest.raises(ValueError, match="não gravado"):
            uow.pedidos.save(replace(NOVO, id=99))


def test_timestamp_conversion_round_trip():
    brasilia = AGORA.astimezone(timezone(timedelta(hours=-3)))
    assert do_banco(para_banco(brasilia)) == AGORA
    assert (para_banco(None), do_banco(None)) == (None, None)
