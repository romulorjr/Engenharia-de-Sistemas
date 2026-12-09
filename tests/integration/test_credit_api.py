"""RN01, D-4a, D-4b, D-Q7 (#7): POST /credito e GET /status via HTTP."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.domain.machine import EstadoMaquina


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def credito(client) -> float:
    return client.get("/status").json()["credito"]


def test_post_credito_accumulates(client):
    """10.00 e depois 5.00: o saldo acumula, escrito com duas casas."""
    primeira = client.post("/credito", json={"valor": 10.00})
    assert primeira.status_code == 200
    assert primeira.content == b'{"credito":10.00}'
    assert client.post("/credito", json={"valor": 5}).content == b'{"credito":15.00}'


def test_credit_survives_restart(settings, clock):
    with TestClient(create_app(settings, clock=clock)) as client:
        assert client.post("/credito", json={"valor": 2.00}).status_code == 200
    with TestClient(create_app(settings, clock=clock)) as client:
        assert client.get("/status").content == b'{"estado":"PRONTA","credito":2.00}'


@pytest.mark.parametrize(
    ("corpo", "motivo"),
    [
        ({"valor": "abc"}, "TIPO_INVALIDO"),
        ({"valor": -1}, "ABAIXO_DO_MINIMO"),
        ({"valor": 10.005}, "CASAS_DECIMAIS"),
        ({}, "CAMPO_OBRIGATORIO"),
    ],
)
def test_post_credito_validation_errors(client, corpo, motivo):
    resposta = client.post("/credito", json=corpo)
    assert resposta.status_code == 400
    assert resposta.json()["erro"] == "DADOS_INVALIDOS"
    assert resposta.json()["detalhes"] == [{"campo": "valor", "motivo": motivo}]
    assert credito(client) == 0


def test_post_credito_denomination_error(client):
    """Formato válido, valor fora do RN01: 400 sem detalhes, com os valores aceitos."""
    resposta = client.post("/credito", json={"valor": 0.25})
    assert resposta.status_code == 400
    assert resposta.json() == {
        "erro": "DADOS_INVALIDOS",
        "mensagem": "Valor não aceito. Valores aceitos: "
        "R$ 0,50, R$ 1,00, R$ 2,00, R$ 5,00, R$ 10,00 e R$ 20,00.",
    }
    assert credito(client) == 0


@pytest.mark.parametrize(
    ("estado", "status_http", "erro"),
    [
        (EstadoMaquina.PREPARANDO, 409, "MAQUINA_OCUPADA"),
        (EstadoMaquina.MANUTENCAO, 503, "MAQUINA_EM_MANUTENCAO"),
        (EstadoMaquina.AGUARDANDO_LIMPEZA, 503, "LIMPEZA_PENDENTE"),
    ],
)
def test_post_credito_state_errors(client, uow_factory, em_preparo, estado, status_http, erro):
    if estado is EstadoMaquina.PREPARANDO:
        em_preparo(credito_restante=100)
    else:
        gravar(uow_factory, estado=estado, credito_centavos=100)
    resposta = client.post("/credito", json={"valor": 1.00})
    assert (resposta.status_code, resposta.json()["erro"]) == (status_http, erro)
    assert credito(client) == 1.0


def test_post_credito_limit_error(client, uow_factory):
    """45.00 + 10.00 é recusado inteiro; 45.00 + 5.00 chega a 50.00."""
    gravar(uow_factory, credito_centavos=4500)
    recusada = client.post("/credito", json={"valor": 10.00})
    assert recusada.status_code == 400
    assert recusada.json() == {
        "erro": "LIMITE_CREDITO_EXCEDIDO",
        "mensagem": "O crédito não pode passar de R$ 50,00.",
    }
    assert credito(client) == 45.0
    assert client.post("/credito", json={"valor": 5.00}).content == b'{"credito":50.00}'


def test_get_status_initial(client):
    resposta = client.get("/status")
    assert resposta.status_code == 200
    assert resposta.content == b'{"estado":"PRONTA","credito":0.00}'


def test_openapi_documents_credit_and_status(client):
    paths = client.get("/openapi.json").json()["paths"]
    credito_op = paths["/credito"]["post"]
    assert {"200", "400", "409", "503"} <= set(credito_op["responses"])
    assert "0.50, 1.00, 2.00, 5.00, 10.00 e 20.00" in credito_op["description"]
    assert "200" in paths["/status"]["get"]["responses"]
