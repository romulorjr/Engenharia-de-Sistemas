"""ENG-API (#18), D-4e, ADRs 0005 e 0007: dinheiro na entrada e na saída via HTTP."""

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel

from maquina_cafe.api.app import create_app
from maquina_cafe.api.money import LIMITE_CENTAVOS, ReaisEntrada, ReaisSaida


class Credito(BaseModel):
    valor: ReaisEntrada


class Preco(BaseModel):
    preco: ReaisSaida
    zero: ReaisSaida
    total: ReaisSaida


class Cardapio(BaseModel):
    itens: list[Preco]


@pytest.fixture
def client(settings):
    app = create_app(settings)

    def inserir(credito: Credito) -> dict:
        return {"centavos": credito.valor}

    def preco() -> Preco:
        return Preco(preco=450, zero=0, total=1700)

    def cardapio() -> dict:
        return {"itens": [{"preco": 650, "zero": 0, "total": 5}]}

    def fora_da_faixa() -> Preco:
        return Preco(preco=LIMITE_CENTAVOS, zero=0, total=0)

    app.add_api_route("/teste/credito", inserir, methods=["POST"])
    app.add_api_route("/teste/preco", preco, methods=["GET"], response_model=Preco)
    app.add_api_route("/teste/cardapio", cardapio, methods=["GET"], response_model=Cardapio)
    app.add_api_route("/teste/fora", fora_da_faixa, methods=["GET"], response_model=Preco)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.mark.parametrize(
    ("corpo", "centavos"),
    [
        (b'{"valor": 0}', 0),
        (b'{"valor": 0.5}', 50),
        (b'{"valor": 10}', 1000),
        (b'{"valor": 10.5}', 1050),
        (b'{"valor": 10.50}', 1050),
        (b'{"valor": 49.99}', 4999),
        (b'{"valor": 50.00}', 5000),
        (b'{"valor": 999999999999.99}', LIMITE_CENTAVOS - 1),
    ],
)
def test_money_api_input_accepted(client, corpo, centavos):
    resposta = client.post(
        "/teste/credito", content=corpo, headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 200
    assert resposta.json() == {"centavos": centavos}


@pytest.mark.parametrize(
    ("corpo", "motivo"),
    [
        (b'{"valor": 10.505}', "CASAS_DECIMAIS"),
        (b'{"valor": -1}', "ABAIXO_DO_MINIMO"),
        (b'{"valor": -0.01}', "ABAIXO_DO_MINIMO"),
        (b'{"valor": true}', "TIPO_INVALIDO"),
        (b'{"valor": "10.00"}', "TIPO_INVALIDO"),
        (b'{"valor": null}', "TIPO_INVALIDO"),
        (b'{"valor": NaN}', "VALOR_NAO_FINITO"),
        (b'{"valor": Infinity}', "VALOR_NAO_FINITO"),
        (b'{"valor": 1000000000000}', "ACIMA_DO_MAXIMO"),
        (b"{}", "CAMPO_OBRIGATORIO"),
    ],
)
def test_money_api_input_rejected(client, corpo, motivo):
    """Valores recusados viram 400 com o campo e o motivo, inclusive NaN no corpo bruto."""
    resposta = client.post(
        "/teste/credito", content=corpo, headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 400
    assert resposta.json()["erro"] == "DADOS_INVALIDOS"
    assert resposta.json()["detalhes"] == [{"campo": "valor", "motivo": motivo}]


def test_money_rendered_with_two_decimals(client):
    """ADR 0007: rota comum com response_model escreve 4.50, 0.00 e 17.00 no corpo bruto."""
    resposta = client.get("/teste/preco")
    assert resposta.status_code == 200
    assert resposta.headers["content-type"] == "application/json"
    assert resposta.text == '{"preco":4.50,"zero":0.00,"total":17.00}'


def test_money_rendered_with_two_decimals_when_nested_and_returned_as_dict(client):
    resposta = client.get("/teste/cardapio")
    assert resposta.text == '{"itens":[{"preco":6.50,"zero":0.00,"total":0.05}]}'


def test_money_out_of_range_on_output_is_internal_error(client):
    """Valor impossível na saída vira 500, nunca um número errado (ADR 0007)."""
    resposta = client.get("/teste/fora")
    assert resposta.status_code == 500
    assert resposta.json()["erro"] == "ERRO_INTERNO"


def test_error_responses_also_use_money_response(client):
    resposta = client.post("/teste/credito", json={"valor": 1.001})
    assert resposta.text.startswith('{"erro":"DADOS_INVALIDOS","mensagem":"Dados inválidos:')
