"""Fixtures dos testes de integração (aplicação FastAPI completa)."""

from collections.abc import Iterator
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.config import Settings
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


@pytest.fixture
def client(settings: Settings, clock) -> Iterator[TestClient]:
    """Cliente HTTP da aplicação criada com a configuração e o relógio de teste."""
    with TestClient(create_app(settings, clock=clock)) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client: TestClient, settings: Settings) -> dict[str, str]:
    """Cabeçalho ``Authorization`` com um token válido do operador (contrato C-06)."""
    credenciais = {"usuario": settings.operador_usuario, "senha": settings.operador_senha}
    resposta = client.post("/operador/login", json=credenciais)
    assert resposta.status_code == 200, resposta.text
    return {"Authorization": f"Bearer {resposta.json()['token']}"}


@pytest.fixture
def uow_factory(client: TestClient) -> UnitOfWorkFactory:
    """Unidades de trabalho no banco de teste já inicializado pelo ``client`` (contrato C-03).

    Use para preparar o estado antes da requisição (crédito, estoque, estado) e para
    conferir o banco depois dela.
    """
    return client.app.state.unit_of_work_factory


@pytest.fixture
def em_preparo(client: TestClient, uow_factory: UnitOfWorkFactory):
    """Põe a máquina em PREPARANDO pelo fluxo real: um expresso (R$ 4,00, 5 s) aceito.

    ``em_preparo(credito_restante)`` deixa ``credito_restante`` centavos depois do pedido.
    """

    def preparar(credito_restante: int = 0) -> int:
        with uow_factory() as uow:
            maquina = uow.maquina.get()
            uow.maquina.save(replace(maquina, credito_centavos=credito_restante + 400))
        resposta = client.post("/pedidos", json={"produtoId": 1, "acucar": 0})
        assert resposta.status_code == 201, resposta.text
        return resposta.json()["id"]

    return preparar
