"""ENG-API (#18), D-4e, ADRs 0005 e 0007: dinheiro na fronteira da API."""

import pytest
from pydantic_core import PydanticCustomError

from maquina_cafe.api.money import LIMITE_CENTAVOS, cents_from_reais, reais_from_cents
from maquina_cafe.api.responses import MoneyJSONResponse, encode_json


@pytest.mark.parametrize(
    ("reais", "centavos"),
    [
        (0, 0),
        (0.5, 50),
        (10, 1000),
        (10.5, 1050),
        (49.99, 4999),
        (50.0, 5000),
        (999999999999.99, LIMITE_CENTAVOS - 1),
        (1e2, 10000),
        (-0.0, 0),
    ],
)
def test_cents_from_reais_accepts_up_to_two_decimals(reais, centavos):
    """Partições válidas e o maior valor aceito (limite de 10^14 centavos)."""
    assert cents_from_reais(reais) == centavos


@pytest.mark.parametrize(
    ("valor", "motivo"),
    [
        (10.505, "CASAS_DECIMAIS"),
        (0.001, "CASAS_DECIMAIS"),
        (-1, "ABAIXO_DO_MINIMO"),
        (-0.01, "ABAIXO_DO_MINIMO"),
        (True, "TIPO_INVALIDO"),
        ("10.00", "TIPO_INVALIDO"),
        (None, "TIPO_INVALIDO"),
        ([10], "TIPO_INVALIDO"),
        (float("nan"), "VALOR_NAO_FINITO"),
        (float("inf"), "VALOR_NAO_FINITO"),
        (float("-inf"), "VALOR_NAO_FINITO"),
        (1e12, "ACIMA_DO_MAXIMO"),
        (10**12, "ACIMA_DO_MAXIMO"),
    ],
)
def test_cents_from_reais_rejects_with_reason(valor, motivo):
    """Cada recusa traz o motivo da lista fechada (ADR 0003, adendo de 29/11)."""
    with pytest.raises(PydanticCustomError) as recusa:
        cents_from_reais(valor)
    assert recusa.value.type == motivo


@pytest.mark.parametrize(
    ("centavos", "reais"), [(0, 0.0), (350, 3.5), (450, 4.5), (5000, 50.0), (1, 0.01)]
)
def test_reais_from_cents(centavos, reais):
    assert reais_from_cents(centavos) == reais


@pytest.mark.parametrize("centavos", [-1, LIMITE_CENTAVOS])
def test_reais_from_cents_rejects_out_of_range(centavos):
    with pytest.raises(ValueError, match="fora da faixa"):
        reais_from_cents(centavos)


def test_encode_json_writes_floats_with_two_decimals_everywhere():
    conteudo = {
        "a": 1.5,
        "b": [0.0, {"c": 2.25}],
        "d": "ação",
        "e": None,
        "f": True,
        "g": 3,
        "h": (17.0,),
    }
    assert encode_json(conteudo) == (
        '{"a":1.50,"b":[0.00,{"c":2.25}],"d":"ação","e":null,"f":true,"g":3,"h":[17.00]}'
    )


@pytest.mark.parametrize("valor", [float("nan"), float("inf")])
def test_encode_json_rejects_non_finite_floats(valor):
    with pytest.raises(ValueError, match="não finitos"):
        encode_json({"preco": valor})


def test_money_response_render_is_utf8_json():
    resposta = MoneyJSONResponse({"mensagem": "Crédito", "ação": 3.5}, status_code=201)
    assert resposta.body == '{"mensagem":"Crédito","ação":3.50}'.encode()
    assert resposta.status_code == 201
    assert resposta.media_type == "application/json"


@pytest.mark.parametrize("centavos", [0, 1, 5, 450, 4999, 123456, LIMITE_CENTAVOS - 1])
def test_round_trip_cents_to_text_is_exact(centavos):
    """ADR 0007: centavos → float → texto com duas casas reproduz os centavos."""
    texto = encode_json(reais_from_cents(centavos))
    inteiro, fracao = texto.split(".")
    assert int(inteiro) * 100 + int(fracao) == centavos
