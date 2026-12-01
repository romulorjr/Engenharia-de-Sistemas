"""RN09, EST01, D-4f (#14): POST /operador/estoque/reabastecer via HTTP."""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.stock import ItemEstoque

URL = "/operador/estoque/reabastecer"


@pytest.fixture
def em_manutencao(uow_factory):
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), estado=EstadoMaquina.MANUTENCAO))
        uow.estoque.set(ItemEstoque.CAFE, 492)


def cafe(uow_factory) -> int:
    with uow_factory() as uow:
        return uow.estoque.get_all()[ItemEstoque.CAFE]


def test_refill_endpoint_in_maintenance(client, auth_headers, uow_factory, em_manutencao):
    resposta = client.post(URL, json={"item": "cafe", "quantidade": 8}, headers=auth_headers)
    assert resposta.status_code == 200
    assert resposta.json() == {"item": "cafe", "atual": 500, "capacidade": 500, "nivelBaixo": False}
    assert cafe(uow_factory) == 500


def test_refill_endpoint_errors(client, auth_headers, uow_factory, em_manutencao):
    """401 sem token; 422 acima da capacidade; 409 fora de MANUTENCAO; estoque inalterado."""
    corpo = {"item": "cafe", "quantidade": 8}
    assert client.post(URL, json=corpo).status_code == 401
    excesso = client.post(URL, json={"item": "cafe", "quantidade": 9}, headers=auth_headers)
    assert (excesso.status_code, excesso.json()) == (
        422,
        {
            "erro": "CAPACIDADE_EXCEDIDA",
            "mensagem": "A reposição ultrapassa a capacidade do reservatório: "
            "café 492 + 9 > 500 g.",
        },
    )
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), estado=EstadoMaquina.PRONTA))
    fora = client.post(URL, json=corpo, headers=auth_headers)
    assert (fora.status_code, fora.json()["erro"]) == (409, "ESTADO_INVALIDO")
    assert cafe(uow_factory) == 492


@pytest.mark.parametrize(
    ("corpo", "campo", "motivo"),
    [
        ({"item": "mel", "quantidade": 1}, "item", "VALOR_INVALIDO"),
        ({"item": "cafe", "quantidade": 0}, "quantidade", "ABAIXO_DO_MINIMO"),
        ({"item": "cafe", "quantidade": -1}, "quantidade", "ABAIXO_DO_MINIMO"),
        ({"item": "cafe", "quantidade": 1.5}, "quantidade", "TIPO_INVALIDO"),
        ({"item": "cafe"}, "quantidade", "CAMPO_OBRIGATORIO"),
    ],
)
def test_refill_validation_errors(client, auth_headers, em_manutencao, corpo, campo, motivo):
    resposta = client.post(URL, json=corpo, headers=auth_headers)
    assert resposta.status_code == 400
    assert resposta.json()["detalhes"] == [{"campo": campo, "motivo": motivo}]


def test_refill_survives_restart(settings, clock, client, auth_headers, em_manutencao):
    client.post(URL, json={"item": "cafe", "quantidade": 8}, headers=auth_headers)
    with TestClient(create_app(settings, clock=clock)) as outro:
        cabecalho = {"Authorization": auth_headers["Authorization"]}
        reservatorios = outro.get("/operador/estoque", headers=cabecalho).json()["reservatorios"]
    assert reservatorios[1] == {
        "item": "cafe",
        "atual": 500,
        "capacidade": 500,
        "nivelBaixo": False,
    }


def test_openapi_documents_refill(client):
    operacao = client.get("/openapi.json").json()["paths"][URL]["post"]
    assert {"200", "400", "401", "409", "422"} <= set(operacao["responses"])
    assert operacao["security"] == [{"HTTPBearer": []}]
