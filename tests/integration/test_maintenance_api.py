"""RN08, RN11, D-4f (#13): POST /operador/manutencao via HTTP."""

from dataclasses import replace

import pytest

from maquina_cafe.domain.order import StatusPedido

URL = "/operador/manutencao"


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def estado(client) -> str:
    return client.get("/status").json()["estado"]


def test_maintenance_round_trip(client, auth_headers):
    entrar = client.post(URL, json={"acao": "ENTRAR"}, headers=auth_headers)
    assert (entrar.status_code, entrar.content) == (200, b'{"estado":"MANUTENCAO"}')
    assert estado(client) == "MANUTENCAO"
    sair = client.post(URL, json={"acao": "SAIR"}, headers=auth_headers)
    assert sair.content == b'{"estado":"PRONTA"}'
    assert estado(client) == "PRONTA"


def test_exit_with_pending_cleaning_api(client, auth_headers, uow_factory):
    gravar(uow_factory, preparos_desde_limpeza=30)
    client.post(URL, json={"acao": "ENTRAR"}, headers=auth_headers)
    sair = client.post(URL, json={"acao": "SAIR"}, headers=auth_headers)
    assert sair.json() == {"estado": "AGUARDANDO_LIMPEZA"}


@pytest.mark.parametrize("passos", [["ENTRAR", "ENTRAR"], ["SAIR"]])
def test_maintenance_invalid_transitions_api(client, auth_headers, passos):
    *antes, ultimo = passos
    for acao in antes:
        client.post(URL, json={"acao": acao}, headers=auth_headers)
    esperado = estado(client)
    resposta = client.post(URL, json={"acao": ultimo}, headers=auth_headers)
    assert (resposta.status_code, resposta.json()["erro"]) == (409, "ESTADO_INVALIDO")
    assert estado(client) == esperado


def test_enter_maintenance_concludes_due_preparation_first(
    client, auth_headers, clock, uow_factory, em_preparo
):
    """Expresso (5 s) em preparo: +4 s → 409; +5 s → 200, pedido CONCLUIDO e contador 1."""
    pedido = em_preparo()
    clock.advance(4)
    assert client.post(URL, json={"acao": "ENTRAR"}, headers=auth_headers).status_code == 409
    clock.advance(1)
    assert client.post(URL, json={"acao": "ENTRAR"}, headers=auth_headers).status_code == 200
    with uow_factory() as uow:
        assert uow.pedidos.get(pedido).status is StatusPedido.CONCLUIDO
        assert uow.maquina.get().preparos_desde_limpeza == 1


@pytest.mark.parametrize("corpo", [{"acao": "ENTRAR"}, {"acao": "LIMPAR"}, {}])
def test_maintenance_requires_token(client, clock, auth_headers, corpo):
    """Sem token (mesmo com corpo inválido) e com token expirado: 401; estado inalterado."""
    sem_token = client.post(URL, json=corpo)
    assert sem_token.status_code == 401
    assert sem_token.headers["WWW-Authenticate"] == "Bearer"
    clock.advance(3600)
    assert client.post(URL, json={"acao": "ENTRAR"}, headers=auth_headers).status_code == 401
    assert estado(client) == "PRONTA"


@pytest.mark.parametrize(
    ("corpo", "motivo"),
    [
        ({}, "CAMPO_OBRIGATORIO"),
        ({"acao": 1}, "VALOR_INVALIDO"),
        ({"acao": "LIMPAR"}, "VALOR_INVALIDO"),
    ],
)
def test_maintenance_validation_errors(client, auth_headers, corpo, motivo):
    resposta = client.post(URL, json=corpo, headers=auth_headers)
    assert resposta.status_code == 400
    assert resposta.json()["detalhes"] == [{"campo": "acao", "motivo": motivo}]


def test_openapi_documents_maintenance(client):
    operacao = client.get("/openapi.json").json()["paths"][URL]["post"]
    assert {"200", "400", "401", "409"} <= set(operacao["responses"])
    assert operacao["security"] == [{"bearerAuth": []}]
