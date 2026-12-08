"""EST01, RN11 (#6): GET /operador/estoque via HTTP."""

from dataclasses import replace

from maquina_cafe.domain.stock import ItemEstoque

URL = "/operador/estoque"


def test_stock_endpoint_pdf_example(client, auth_headers, uow_factory):
    """Depois do exemplo do PDF (cappuccino com 2 açúcares), a resposta do exemplo 9."""
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), credito_centavos=1000))
    client.post("/pedidos", json={"produtoId": 4, "acucar": 2})
    resposta = client.get(URL, headers=auth_headers)
    assert resposta.status_code == 200
    assert resposta.json() == {
        "reservatorios": [
            {"item": "agua", "atual": 1960, "capacidade": 2000, "nivelBaixo": False},
            {"item": "cafe", "atual": 492, "capacidade": 500, "nivelBaixo": False},
            {"item": "leite", "atual": 900, "capacidade": 1000, "nivelBaixo": False},
            {"item": "chocolate", "atual": 395, "capacidade": 400, "nivelBaixo": False},
            {"item": "acucar", "atual": 290, "capacidade": 300, "nivelBaixo": False},
            {"item": "copos", "atual": 49, "capacidade": 50, "nivelBaixo": False},
        ]
    }


def test_stock_endpoint_reports_low_levels(client, auth_headers, uow_factory):
    with uow_factory() as uow:
        uow.estoque.set(ItemEstoque.CAFE, 99)
        uow.estoque.set(ItemEstoque.COPOS, 10)
    baixos = {
        r["item"]: r["nivelBaixo"]
        for r in client.get(URL, headers=auth_headers).json()["reservatorios"]
    }
    assert baixos == {
        "agua": False,
        "cafe": True,
        "leite": False,
        "chocolate": False,
        "acucar": False,
        "copos": False,
    }


def test_stock_requires_token(client):
    """Exemplo 8 do PDF."""
    resposta = client.get(URL)
    assert (resposta.status_code, resposta.json()) == (
        401,
        {"erro": "NAO_AUTORIZADO", "mensagem": "Token ausente ou inválido."},
    )


def test_openapi_documents_stock(client):
    operacao = client.get("/openapi.json").json()["paths"][URL]["get"]
    assert {"200", "401"} <= set(operacao["responses"])
    assert operacao["security"] == [{"HTTPBearer": []}]
