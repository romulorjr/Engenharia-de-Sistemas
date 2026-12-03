"""CAT01, RN10, D-Q3 (#5): GET /produtos."""

from dataclasses import replace

from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.stock import ItemEstoque


def test_menu_endpoint_lists_five_drinks(client):
    """200 com as cinco bebidas em ordem, preço com duas casas e tempo de preparo."""
    resposta = client.get("/produtos")
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert [(p["id"], p["nome"], p["preco"], p["tempoPreparoSegundos"]) for p in corpo] == [
        (1, "Café expresso", 4.0, 5),
        (2, "Café longo", 4.5, 8),
        (3, "Café com leite", 6.0, 10),
        (4, "Cappuccino", 6.5, 12),
        (5, "Chocolate quente", 7.0, 12),
    ]
    assert all(p["disponivel"] is True for p in corpo)
    assert b'"preco":4.00' in resposta.content
    assert b'"preco":6.50' in resposta.content


def test_menu_shows_price_from_database(client, uow_factory):
    with uow_factory() as uow:
        uow.precos.set(4, 525)
    assert b'"id":4,"nome":"Cappuccino","preco":5.25' in client.get("/produtos").content


def test_menu_reflects_stock_changes(client, uow_factory):
    """Com 7 g de café, as quatro bebidas com café ficam indisponíveis."""
    with uow_factory() as uow:
        uow.estoque.set(ItemEstoque.CAFE, 7)
    disponiveis = {p["id"]: p["disponivel"] for p in client.get("/produtos").json()}
    assert disponiveis == {1: False, 2: False, 3: False, 4: False, 5: True}


def test_menu_availability_ignores_state_and_credit(client, uow_factory):
    antes = client.get("/produtos").json()
    with uow_factory() as uow:
        maquina = uow.maquina.get()
        uow.maquina.save(replace(maquina, estado=EstadoMaquina.MANUTENCAO, credito_centavos=0))
    assert client.get("/produtos").json() == antes


def test_openapi_documents_menu(client):
    operacao = client.get("/openapi.json").json()["paths"]["/produtos"]["get"]
    esquema = operacao["responses"]["200"]["content"]["application/json"]["schema"]
    assert esquema["type"] == "array"
    assert esquema["items"]["$ref"].endswith("/ProdutoResponse")
    assert "D-Q3" in operacao["description"]
