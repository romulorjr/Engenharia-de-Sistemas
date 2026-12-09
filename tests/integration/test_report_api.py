"""RN12, D-4c, D-Q6 (#17): GET /operador/relatorio via HTTP.

Relógio falso: início em 30/11/2026 17:00:00 UTC (14:00 em Brasília).
"""

from dataclasses import replace

import pytest

URL = "/operador/relatorio"
NOVEMBRO = {"from": "2026-11-01T00:00:00", "to": "2026-11-30T23:59:59"}


@pytest.fixture
def vendas(client, clock, uow_factory, auth_headers):
    """Expresso, cappuccino e cappuccino concluídos; um chocolate cancelado; um longo em preparo."""
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), credito_centavos=5000))
    for produto, segundos in ((1, 5), (4, 12), (4, 12)):
        client.post("/pedidos", json={"produtoId": produto, "acucar": 0})
        clock.advance(segundos)
    cancelado = client.post("/pedidos", json={"produtoId": 5, "acucar": 0}).json()["id"]
    client.post(f"/pedidos/{cancelado}/cancelar")
    client.post("/pedidos", json={"produtoId": 2, "acucar": 0})


def test_sales_report_period_and_cancellations(client, auth_headers, vendas):
    resposta = client.get(URL, params=NOVEMBRO, headers=auth_headers)
    assert resposta.status_code == 200
    assert resposta.content == (
        b'{"from":"2026-11-01T00:00:00-03:00","to":"2026-11-30T23:59:59-03:00",'
        b'"quantidadeTotal":3,"faturamentoTotal":17.00,"porBebida":['
        b'{"produtoId":1,"produto":"Caf\xc3\xa9 expresso","quantidade":1,"faturamento":4.00},'
        b'{"produtoId":4,"produto":"Cappuccino","quantidade":2,"faturamento":13.00}]}'
    )


def test_report_includes_due_preparation(client, clock, auth_headers, vendas):
    """O café longo (8 s) vence sem consulta antes e entra no relatório."""
    clock.advance(8)
    assert client.get(URL, params=NOVEMBRO, headers=auth_headers).json()["quantidadeTotal"] == 4


def test_report_period_limits_are_inclusive(client, auth_headers, vendas):
    """O expresso conclui às 14:00:05 em Brasília: período de um segundo exato o inclui."""
    exato = {"from": "2026-11-30T14:00:05", "to": "2026-11-30T14:00:05"}
    assert client.get(URL, params=exato, headers=auth_headers).json()["quantidadeTotal"] == 1
    antes = {"from": "2026-11-30T14:00:00", "to": "2026-11-30T14:00:04"}
    assert client.get(URL, params=antes, headers=auth_headers).json()["quantidadeTotal"] == 0


@pytest.mark.parametrize(
    "periodo",
    [
        {"from": "2026-11-01T03:00:00Z", "to": "2026-12-01T02:59:59Z"},
        {"from": "2026-11-01T03:00:00+00:00", "to": "2026-12-01T02:59:59+00:00"},
        {"from": "2026-11-01T00:00:00-03:00", "to": "2026-11-30T23:59:59-03:00"},
    ],
)
def test_report_period_timezones(client, auth_headers, vendas, periodo):
    resposta = client.get(URL, params=periodo, headers=auth_headers).json()
    assert (resposta["from"], resposta["quantidadeTotal"]) == ("2026-11-01T00:00:00-03:00", 3)


@pytest.mark.parametrize(
    ("params", "detalhes", "mensagem"),
    [
        ({"from": "2026-11-01", "to": "2026-11-30T23:59:59"}, [("from", "FORMATO_INVALIDO")], None),
        ({"to": "2026-11-30T23:59:59"}, [("from", "CAMPO_OBRIGATORIO")], None),
        (
            {"from": "2026-12-01T00:00:00", "to": "2026-11-30T23:59:59"},
            None,
            "O parâmetro 'from' deve ser anterior ou igual a 'to'.",
        ),
    ],
)
def test_report_invalid_input(client, auth_headers, params, detalhes, mensagem):
    corpo = client.get(URL, params=params, headers=auth_headers).json()
    assert corpo["erro"] == "DADOS_INVALIDOS"
    if detalhes:
        assert corpo["detalhes"] == [{"campo": c, "motivo": m} for c, m in detalhes]
    else:
        assert (corpo["mensagem"], "detalhes" in corpo) == (mensagem, False)


def test_report_requires_token(client):
    assert client.get(URL, params=NOVEMBRO).status_code == 401


def test_openapi_documents_report(client):
    operacao = client.get("/openapi.json").json()["paths"][URL]["get"]
    parametros = {p["name"]: p for p in operacao["parameters"]}
    assert parametros["from"]["required"]
    assert parametros["to"]["required"]
    assert "pattern" in parametros["from"]["schema"]
    assert {"200", "400", "401"} <= set(operacao["responses"])
    assert operacao["security"] == [{"bearerAuth": []}]
