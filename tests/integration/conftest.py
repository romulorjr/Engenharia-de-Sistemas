"""Fixtures dos testes de integração (aplicação FastAPI completa)."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.config import Settings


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
