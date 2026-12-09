"""RN10, D-4b, D-4f (#16): PUT /operador/produtos/{id}/preco via HTTP."""

from dataclasses import replace

import pytest

from maquina_cafe.domain.machine import EstadoMaquina

URL = "/operador/produtos/{}/preco"


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def preco(uow_factory, produto_id: int = 4) -> int:
    with uow_factory() as uow:
        return uow.precos.get(produto_id)


def test_price_update_and_snapshot(client, clock, auth_headers, uow_factory):
    gravar(uow_factory, credito_centavos=2000)
    antigo = client.post("/pedidos", json={"produtoId": 4, "acucar": 0}).json()["id"]
    resposta = client.put(URL.format(4), json={"preco": 6.75}, headers=auth_headers)
    assert resposta.status_code == 200
    assert resposta.content == (
        b'{"id":4,"nome":"Cappuccino","preco":6.75,"tempoPreparoSegundos":12,"disponivel":true}'
    )
    assert b'"id":4,"nome":"Cappuccino","preco":6.75' in client.get("/produtos").content
    clock.advance(12)
    novo = client.post("/pedidos", json={"produtoId": 4, "acucar": 0}).json()
    assert novo["preco"] == 6.75
    with uow_factory() as uow:
        assert uow.pedidos.get(antigo).preco_centavos == 650


@pytest.mark.parametrize("estado", [EstadoMaquina.MANUTENCAO, EstadoMaquina.AGUARDANDO_LIMPEZA])
def test_price_update_in_any_state(client, auth_headers, uow_factory, estado):
    gravar(uow_factory, estado=estado)
    assert client.put(URL.format(1), json={"preco": 4.25}, headers=auth_headers).status_code == 200
    assert preco(uow_factory, 1) == 425


@pytest.mark.parametrize(
    ("corpo", "detalhes"),
    [
        ({"preco": 0}, None),
        ({"preco": -1}, "ABAIXO_DO_MINIMO"),
        ({"preco": 6.755}, "CASAS_DECIMAIS"),
        ({"preco": "x"}, "TIPO_INVALIDO"),
        ({}, "CAMPO_OBRIGATORIO"),
    ],
)
def test_price_update_validation_errors(client, auth_headers, uow_factory, corpo, detalhes):
    resposta = client.put(URL.format(4), json=corpo, headers=auth_headers)
    assert (resposta.status_code, resposta.json()["erro"]) == (400, "DADOS_INVALIDOS")
    if detalhes is None:
        assert resposta.json()["mensagem"] == "O preço deve ser maior que zero."
        assert "detalhes" not in resposta.json()
    else:
        assert resposta.json()["detalhes"] == [{"campo": "preco", "motivo": detalhes}]
    assert preco(uow_factory) == 650


def test_price_update_unknown_drink_and_token(client, auth_headers):
    assert client.put(URL.format(9), json={"preco": 5}, headers=auth_headers).status_code == 404
    invalido = client.put(URL.format("abc"), json={"preco": 5}, headers=auth_headers)
    assert invalido.json()["detalhes"] == [{"campo": "id", "motivo": "TIPO_INVALIDO"}]
    assert client.put(URL.format(4), json={"preco": 5}).status_code == 401


def test_openapi_documents_price_update(client):
    operacao = client.get("/openapi.json").json()["paths"]["/operador/produtos/{id}/preco"]["put"]
    assert {"200", "400", "401", "404"} <= set(operacao["responses"])
    assert operacao["security"] == [{"HTTPBearer": []}]
