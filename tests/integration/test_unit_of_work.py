"""ENG-PERSIST (#4, ADR 0002): unidade de trabalho e repositories da máquina e do estoque.

SQLite em arquivo temporário (ADR 0006), sem a aplicação FastAPI.
"""

import sqlite3
import threading
from collections.abc import Iterator
from dataclasses import replace

import pytest

from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque
from maquina_cafe.persistence.repositories import MissingSeedError
from maquina_cafe.persistence.runtime import Database
from maquina_cafe.services.unit_of_work import (
    EstoqueRepository,
    MaquinaRepository,
    PedidoRepository,
    PrecoRepository,
    UnitOfWork,
    UnitOfWorkFactory,
)


class FalhaNoMeioError(Exception):
    """Erro provocado pelo teste dentro da unidade de trabalho."""


@pytest.fixture
def database_path(tmp_path) -> str:
    return str(tmp_path / "uow.db")


@pytest.fixture
def database(database_path) -> Iterator[Database]:
    banco = Database(f"sqlite:///{database_path}")
    banco.initialize()
    yield banco
    banco.dispose()


def test_repositories_return_domain_objects(database):
    """Máquina inicial e estoque cheio, na ordem do EST01, como objetos do domínio."""
    with database.unit_of_work() as uow:
        assert uow.maquina.get() == MAQUINA_INICIAL
        estoque = uow.estoque.get_all()
    assert list(estoque) == list(ItemEstoque)
    assert estoque == dict(CAPACIDADES)


def public_members(protocolo: type) -> list[str]:
    return [nome for nome in vars(protocolo) if not nome.startswith("_")]


def test_sqlalchemy_unit_of_work_matches_the_service_interface(database):
    """Serviços só conhecem os Protocols de ``services``; a implementação tem os mesmos membros."""
    fabrica: UnitOfWorkFactory = database.unit_of_work
    with fabrica() as uow:
        assert set(UnitOfWork.__annotations__) == {"maquina", "estoque", "precos", "pedidos"}
        pares = [("maquina", MaquinaRepository), ("estoque", EstoqueRepository)]
        pares += [("precos", PrecoRepository), ("pedidos", PedidoRepository)]
        for nome, protocolo in pares:
            repositorio = getattr(uow, nome)
            assert public_members(protocolo)
            for metodo in public_members(protocolo):
                assert callable(getattr(repositorio, metodo)), (nome, metodo)


def test_unit_of_work_commits_on_success(database):
    """Sem exceção, crédito, estado, contador e estoque ficam gravados para a próxima unidade."""
    nova = replace(MAQUINA_INICIAL, estado=EstadoMaquina.MANUTENCAO, credito_centavos=350)
    with database.unit_of_work() as uow:
        uow.maquina.save(replace(nova, preparos_desde_limpeza=7))
        uow.estoque.set(ItemEstoque.CAFE, 492)
    with database.unit_of_work() as uow:
        assert uow.maquina.get() == replace(nova, preparos_desde_limpeza=7)
        assert uow.estoque.get_all()[ItemEstoque.CAFE] == 492


def test_unit_of_work_rolls_back_on_error(database):
    """Exceção no meio do bloco: nada gravado e a exceção continua."""

    def gravar_e_falhar() -> None:
        with database.unit_of_work() as uow:
            uow.maquina.save(replace(MAQUINA_INICIAL, credito_centavos=1000))
            uow.estoque.set(ItemEstoque.COPOS, 49)
            raise FalhaNoMeioError

    with pytest.raises(FalhaNoMeioError):
        gravar_e_falhar()
    with database.unit_of_work() as uow:
        assert uow.maquina.get() == MAQUINA_INICIAL
        assert uow.estoque.get_all()[ItemEstoque.COPOS] == 50


def test_unit_of_work_cannot_be_entered_twice(database):
    uow = database.unit_of_work()
    with uow, pytest.raises(RuntimeError, match="já está aberta"), uow:
        pass


def test_concurrent_increments_are_not_lost(database):
    """Duas threads somam 1 ao crédito 20 vezes cada, em unidades separadas: resultado 40."""
    barrier = threading.Barrier(2)
    errors: list[BaseException] = []

    def incrementar() -> None:
        try:
            barrier.wait()
            for _ in range(20):
                with database.unit_of_work() as uow:
                    maquina = uow.maquina.get()
                    credito = maquina.credito_centavos + 1
                    uow.maquina.save(replace(maquina, credito_centavos=credito))
        except BaseException as error:  # reportado pelo assert abaixo
            errors.append(error)

    threads = [threading.Thread(target=incrementar) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert errors == []
    with database.unit_of_work() as uow:
        assert uow.maquina.get().credito_centavos == 40


@pytest.mark.parametrize(
    ("statement", "ler"),
    [
        ("DELETE FROM maquina", lambda uow: uow.maquina.get()),
        ("DELETE FROM maquina", lambda uow: uow.maquina.save(MAQUINA_INICIAL)),
        ("DELETE FROM reservatorio WHERE item = 'leite'", lambda uow: uow.estoque.get_all()),
        (
            "DELETE FROM reservatorio WHERE item = 'leite'",
            lambda uow: uow.estoque.set(ItemEstoque.LEITE, 1),
        ),
    ],
)
def test_repositories_report_missing_seed(database, database_path, statement, ler):
    """Banco sem as linhas da migração 0001 gera erro claro, não um valor inventado."""
    with sqlite3.connect(database_path) as connection:
        connection.execute(statement)
    with database.unit_of_work() as uow, pytest.raises(MissingSeedError):
        ler(uow)
