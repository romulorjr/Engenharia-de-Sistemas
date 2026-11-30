"""RN11, ADR 0004 (#12): login do operador e rotas protegidas via HTTP."""

import logging
from typing import Annotated

import pytest
from fastapi import Depends
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.api.dependencies import Operador, get_clock
from maquina_cafe.services.clock import Clock

NAO_AUTORIZADO = {"erro": "NAO_AUTORIZADO", "mensagem": "Token ausente ou inválido."}


@pytest.fixture
def protected_client(settings, clock):
    """Aplicação com uma rota protegida só de teste (as rotas reais vêm nas próximas issues)."""
    app = create_app(settings, clock=clock)

    def area_do_operador(operador: Operador) -> dict:
        return {"operador": operador}

    app.add_api_route("/operador/teste", area_do_operador, methods=["GET"])
    with TestClient(app) as client:
        yield client


def login(client, settings, **troca):
    corpo = {"usuario": settings.operador_usuario, "senha": settings.operador_senha, **troca}
    return client.post("/operador/login", json=corpo)


def test_login_returns_bearer_token_and_expiry(client, settings):
    resposta = login(client, settings)
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert set(corpo) == {"token", "tipo", "expiraEm"}
    assert corpo["tipo"] == "Bearer"
    assert corpo["expiraEm"] == "2026-11-30T15:00:00-03:00"  # relógio falso: 14:00 + 1 h


def test_login_with_wrong_credentials_returns_401(client, settings):
    resposta = login(client, settings, senha="errada")
    assert resposta.status_code == 401
    assert resposta.headers["www-authenticate"] == "Bearer"
    assert resposta.json() == {
        "erro": "CREDENCIAIS_INVALIDAS",
        "mensagem": "Usuário ou senha inválidos.",
    }


@pytest.mark.parametrize("corpo", [{}, {"usuario": "operador"}, {"usuario": "", "senha": "x"}])
def test_login_validates_body(client, corpo):
    resposta = client.post("/operador/login", json=corpo)
    assert resposta.status_code == 400
    assert resposta.json()["erro"] == "DADOS_INVALIDOS"


@pytest.mark.parametrize(
    "cabecalhos",
    [
        {},
        {"Authorization": "Basic b3BlcmFkb3I6c2VuaGE="},
        {"Authorization": "Bearer"},
        {"Authorization": "Bearer nao.e.jwt"},
    ],
)
def test_protected_route_without_valid_token_returns_401(protected_client, cabecalhos):
    """Exemplo 8 do PDF: sem token válido, 401 NAO_AUTORIZADO."""
    resposta = protected_client.get("/operador/teste", headers=cabecalhos)
    assert resposta.status_code == 401
    assert resposta.json() == NAO_AUTORIZADO
    assert resposta.headers["www-authenticate"] == "Bearer"


def test_protected_route_accepts_token_until_it_expires(protected_client, settings, clock):
    token = login(protected_client, settings).json()["token"]
    cabecalho = {"Authorization": f"Bearer {token}"}
    assert protected_client.get("/operador/teste", headers=cabecalho).json() == {
        "operador": settings.operador_usuario
    }
    clock.advance(3600)
    expirado = protected_client.get("/operador/teste", headers=cabecalho)
    assert expirado.status_code == 401
    assert expirado.json() == NAO_AUTORIZADO


def test_auth_headers_fixture_logs_in(client, auth_headers):
    assert auth_headers["Authorization"].startswith("Bearer ")


def test_secrets_never_reach_logs_or_bodies(client, settings, caplog):
    with caplog.at_level(logging.DEBUG):
        ok = login(client, settings)
        falha = login(client, settings, senha="tentativa-errada")
    token = ok.json()["token"]
    for segredo in (settings.operador_senha, settings.jwt_secret, token, "tentativa-errada"):
        assert segredo not in caplog.text
    for segredo in (settings.operador_senha, settings.jwt_secret, "tentativa-errada"):
        assert segredo not in ok.text
        assert segredo not in falha.text


def test_openapi_documents_login_and_its_401(client):
    operacao = client.get("/openapi.json").json()["paths"]["/operador/login"]["post"]
    assert {"200", "400", "401"} <= set(operacao["responses"])
    exemplos = operacao["responses"]["401"]["content"]["application/json"]["examples"]
    assert set(exemplos) == {"CREDENCIAIS_INVALIDAS"}


def test_get_clock_dependency_returns_app_clock(settings, clock):
    """C-05: as rotas recebem o relógio da aplicação por ``get_clock``."""
    app = create_app(settings, clock=clock)

    def agora(relogio: Annotated[Clock, Depends(get_clock)]) -> dict:
        return {"agora": relogio.now().isoformat()}

    app.add_api_route("/teste/relogio", agora, methods=["GET"])
    with TestClient(app) as client:
        assert client.get("/teste/relogio").json() == {"agora": clock.now().isoformat()}
