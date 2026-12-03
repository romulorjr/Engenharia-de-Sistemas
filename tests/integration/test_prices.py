"""RN10, CAT01 (#5): migração 0002 com os preços do PDF e repository de preços."""

import sqlite3
from collections.abc import Iterator

import pytest
from alembic import command

from maquina_cafe.domain.catalog import CARDAPIO
from maquina_cafe.domain.errors import ProdutoNaoEncontradoError
from maquina_cafe.persistence.initialization import alembic_config
from maquina_cafe.persistence.repositories import MissingSeedError
from maquina_cafe.persistence.runtime import Database


@pytest.fixture
def database_path(tmp_path) -> str:
    return str(tmp_path / "precos.db")


@pytest.fixture
def database(database_path) -> Iterator[Database]:
    banco = Database(f"sqlite:///{database_path}")
    banco.initialize()
    yield banco
    banco.dispose()


def tables(path: str) -> set[str]:
    with sqlite3.connect(path) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
        return {name for (name,) in rows}


def test_price_migration_seeds_pdf_prices(database):
    """Depois da inicialização: 400, 450, 600, 650 e 700 centavos, iguais ao CARDAPIO."""
    with database.unit_of_work() as uow:
        precos = uow.precos.get_all()
    assert precos == {1: 400, 2: 450, 3: 600, 4: 650, 5: 700}
    assert precos == {r.id: r.preco_pdf_centavos for r in CARDAPIO}


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE preco SET preco_centavos = 0 WHERE produto_id = 1",
        "UPDATE preco SET preco_centavos = -1 WHERE produto_id = 1",
        "INSERT INTO preco VALUES (6, 100)",
        "INSERT INTO preco VALUES (0, 100)",
    ],
)
def test_price_constraints(database_path, database, statement):
    with sqlite3.connect(database_path) as connection, pytest.raises(sqlite3.IntegrityError):
        connection.execute(statement)


def test_price_migration_downgrade(database_path, database):
    """downgrade 0001 remove só `preco`; upgrade head recria com a carga."""
    config = alembic_config()
    engine = database._engine
    for passo, revisao, esperado in [
        (command.downgrade, "0001", {"alembic_version", "maquina", "reservatorio"}),
        (command.upgrade, "0002", {"alembic_version", "maquina", "reservatorio", "preco"}),
    ]:
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            passo(config, revisao)
        assert tables(database_path) == esperado
    engine.dispose()
    with database.unit_of_work() as uow:
        assert uow.precos.get(4) == 650


def test_price_repository_roundtrip(database):
    with database.unit_of_work() as uow:
        uow.precos.set(4, 525)
    with database.unit_of_work() as uow:
        assert uow.precos.get(4) == 525
        assert list(uow.precos.get_all()) == [1, 2, 3, 4, 5]
        with pytest.raises(ProdutoNaoEncontradoError):
            uow.precos.get(9)
        with pytest.raises(ProdutoNaoEncontradoError):
            uow.precos.set(9, 100)


def test_price_repository_reports_missing_seed(database_path, database):
    with sqlite3.connect(database_path) as connection:
        connection.execute("DELETE FROM preco WHERE produto_id = 3")
    with database.unit_of_work() as uow, pytest.raises(MissingSeedError, match="3"):
        uow.precos.get_all()
