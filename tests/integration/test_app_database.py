"""ENG-PERSIST, EST01 (#4): a aplicação abre e inicializa o banco na subida.

ADR 0001, adendo de 29/11: um único processo, com aviso se ``WEB_CONCURRENCY`` > 1.
"""

import logging
from dataclasses import replace
from pathlib import Path
from typing import Annotated

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.api.dependencies import get_unit_of_work_factory
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque
from maquina_cafe.persistence.initialization import DatabaseUnavailableError
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


def database_file(settings) -> Path:
    return Path(settings.database_url.removeprefix("sqlite:///"))


def test_creating_the_app_does_not_open_the_database(settings):
    """Só a subida (lifespan) abre o banco: criar a aplicação não cria o arquivo."""
    create_app(settings)
    assert not database_file(settings).exists()


def test_app_lifespan_initializes_database(settings):
    """Primeira subida: arquivo criado, máquina PRONTA e seis reservatórios cheios (EST01)."""
    with TestClient(create_app(settings)) as client, client.app.state.unit_of_work_factory() as uow:
        assert uow.maquina.get() == MAQUINA_INICIAL
        assert uow.estoque.get_all() == dict(CAPACIDADES)
    assert database_file(settings).is_file()


def test_restart_preserves_state_through_the_app(settings):
    """Valores gravados antes de reiniciar a aplicação continuam depois (requisito 3.3)."""
    alterada = replace(MAQUINA_INICIAL, estado=EstadoMaquina.MANUTENCAO, credito_centavos=200)
    with TestClient(create_app(settings)) as client, client.app.state.unit_of_work_factory() as uow:
        uow.maquina.save(alterada)
        uow.estoque.set(ItemEstoque.LEITE, 900)
    with TestClient(create_app(settings)) as client, client.app.state.unit_of_work_factory() as uow:
        assert uow.maquina.get() == alterada
        assert uow.estoque.get_all()[ItemEstoque.LEITE] == 900


def test_app_fails_when_database_cannot_open(settings, tmp_path):
    """URL para pasta inexistente: a subida falha e a mensagem traz a URL."""
    url = f"sqlite:///{tmp_path / 'nao-existe' / 'banco.db'}"
    app = create_app(replace(settings, database_url=url))
    with pytest.raises(DatabaseUnavailableError, match="nao-existe"), TestClient(app):
        pass


def test_unit_of_work_factory_dependency(client, uow_factory):
    """Rotas recebem a fábrica da aplicação por ``get_unit_of_work_factory`` (contrato C-03)."""

    def credito(fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)]) -> dict:
        with fabrica() as uow:
            return {"credito": uow.maquina.get().credito_centavos}

    client.app.add_api_route("/teste/credito", credito, methods=["GET"])
    with uow_factory() as uow:
        uow.maquina.save(replace(MAQUINA_INICIAL, credito_centavos=150))
    assert client.get("/teste/credito").json() == {"credito": 150}


@pytest.mark.parametrize(("valor", "avisa"), [(2, True), (4, True), (1, False), (None, False)])
def test_startup_warns_when_web_concurrency_above_one(settings, caplog, valor, avisa):
    """WEB_CONCURRENCY > 1 gera um aviso com o valor; a aplicação sobe e responde."""
    app = create_app(replace(settings, web_concurrency=valor))
    with caplog.at_level(logging.WARNING, logger="maquina_cafe"), TestClient(app) as client:
        assert client.get("/openapi.json").status_code == 200
    avisos = [r.getMessage() for r in caplog.records if r.name == "maquina_cafe"]
    esperado = (
        f"WEB_CONCURRENCY={valor}: este projeto suporta um único processo; com vários, "
        "cada processo aplica as migrações ao iniciar (ADR 0001, adendo de 29/11/2026)."
    )
    assert avisos == ([esperado] if avisa else [])
