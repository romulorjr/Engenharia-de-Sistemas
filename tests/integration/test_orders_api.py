"""RN02, RN03, RN04, D-4b, ADR 0002 (#9): POST /pedidos via HTTP."""

from dataclasses import replace

import pytest

from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque
from maquina_cafe.persistence.orders import SqlAlchemyPedidoRepository

CAPPUCCINO = {"produtoId": 4, "acucar": 2}


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def retrato(uow_factory):
    """Máquina, estoque e pedido em preparo, para conferir que nada mudou."""
    with uow_factory() as uow:
        return uow.maquina.get(), uow.estoque.get_all(), uow.pedidos.get_em_preparo()


def test_create_order_pdf_example(client, uow_factory):
    """R$ 10,00 + cappuccino com 2 açúcares → 201 do exemplo 3; banco debitado numa transação."""
    gravar(uow_factory, credito_centavos=1000)
    resposta = client.post("/pedidos", json=CAPPUCCINO)
    assert resposta.status_code == 201
    assert resposta.content == (
        b'{"id":1,"produto":"Cappuccino","acucar":2,"status":"EM_PREPARO","preco":6.50,'
        b'"creditoRestante":3.50,"previsaoTermino":"2026-11-30T14:00:12-03:00"}'
    )
    maquina, estoque, pedido = retrato(uow_factory)
    assert maquina == replace(
        MAQUINA_INICIAL, estado=EstadoMaquina.PREPARANDO, credito_centavos=350
    )
    gasto = {item: CAPACIDADES[item] - estoque[item] for item in ItemEstoque}
    assert gasto == {
        ItemEstoque.AGUA: 40,
        ItemEstoque.CAFE: 8,
        ItemEstoque.LEITE: 100,
        ItemEstoque.CHOCOLATE: 5,
        ItemEstoque.ACUCAR: 10,
        ItemEstoque.COPOS: 1,
    }
    assert (pedido.id, pedido.preco_centavos) == (1, 650)


def test_create_order_debits_only_recipe_items(client, uow_factory):
    """Expresso sem açúcar: água, café e 1 copo; leite, chocolate e açúcar continuam cheios."""
    gravar(uow_factory, credito_centavos=400)
    resposta = client.post("/pedidos", json={"produtoId": 1, "acucar": 0})
    assert resposta.json()["creditoRestante"] == 0
    _, estoque, _ = retrato(uow_factory)
    gasto = {item: CAPACIDADES[item] - estoque[item] for item in ItemEstoque}
    assert gasto == {
        **dict.fromkeys(ItemEstoque, 0),
        ItemEstoque.AGUA: 40,
        ItemEstoque.CAFE: 8,
        ItemEstoque.COPOS: 1,
    }


@pytest.mark.parametrize(
    ("corpo", "campo", "motivo"),
    [
        ({"produtoId": 4, "acucar": 4}, "acucar", "ACIMA_DO_MAXIMO"),
        ({"produtoId": 4, "acucar": -1}, "acucar", "ABAIXO_DO_MINIMO"),
        ({"produtoId": 4, "acucar": "2"}, "acucar", "TIPO_INVALIDO"),
        ({"produtoId": 4}, "acucar", "CAMPO_OBRIGATORIO"),
        ({"acucar": 0}, "produtoId", "CAMPO_OBRIGATORIO"),
    ],
)
def test_create_order_validation_errors(client, uow_factory, corpo, campo, motivo):
    gravar(uow_factory, credito_centavos=1000)
    antes = retrato(uow_factory)
    resposta = client.post("/pedidos", json=corpo)
    assert resposta.status_code == 400
    assert resposta.json()["detalhes"] == [{"campo": campo, "motivo": motivo}]
    assert retrato(uow_factory) == antes


@pytest.mark.parametrize(
    ("preparo", "corpo", "status_http", "erro", "mensagem"),
    [
        (
            {},
            {"produtoId": 9, "acucar": 0},
            404,
            "PRODUTO_NAO_ENCONTRADO",
            "Bebida não encontrada.",
        ),
        (
            {"estado": EstadoMaquina.PREPARANDO},
            {"produtoId": 1, "acucar": 0},
            409,
            "MAQUINA_OCUPADA",
            "A máquina está preparando outra bebida.",
        ),
        (
            {"estado": EstadoMaquina.MANUTENCAO},
            CAPPUCCINO,
            503,
            "MAQUINA_EM_MANUTENCAO",
            "A máquina está em manutenção.",
        ),
        (
            {"estado": EstadoMaquina.AGUARDANDO_LIMPEZA},
            CAPPUCCINO,
            503,
            "LIMPEZA_PENDENTE",
            "A máquina aguarda limpeza.",
        ),
        (
            {"credito_centavos": 350},
            {"produtoId": 5, "acucar": 0},
            402,
            "CREDITO_INSUFICIENTE",
            "Crédito de R$ 3,50 não cobre o preço de R$ 7,00.",
        ),
    ],
)
def test_create_order_domain_errors(
    client, uow_factory, em_preparo, preparo, corpo, status_http, erro, mensagem
):
    """Exemplos 4 e 6 do PDF e os demais códigos do ADR 0003; nada muda no banco."""
    if preparo.get("estado") is EstadoMaquina.PREPARANDO:
        em_preparo(credito_restante=1000)
    else:
        gravar(uow_factory, **{"credito_centavos": 1000, **preparo})
    antes = retrato(uow_factory)
    resposta = client.post("/pedidos", json=corpo)
    assert resposta.status_code == status_http
    assert resposta.json() == {"erro": erro, "mensagem": mensagem}
    assert retrato(uow_factory) == antes


def test_create_order_without_stock(client, uow_factory):
    gravar(uow_factory, credito_centavos=1000)
    with uow_factory() as uow:
        uow.estoque.set(ItemEstoque.ACUCAR, 9)
    antes = retrato(uow_factory)
    resposta = client.post("/pedidos", json=CAPPUCCINO)
    assert (resposta.status_code, resposta.json()["erro"]) == (409, "ESTOQUE_INSUFICIENTE")
    assert retrato(uow_factory) == antes


def test_order_rollback_on_midway_failure(client, uow_factory, monkeypatch):
    """Falha ao gravar o pedido, depois de máquina e estoque: nada fica gravado (ADR 0002)."""
    gravar(uow_factory, credito_centavos=1000)
    antes = retrato(uow_factory)

    def falhar(self, pedido):
        raise RuntimeError("falha provocada pelo teste")

    monkeypatch.setattr(SqlAlchemyPedidoRepository, "add", falhar)
    with pytest.raises(RuntimeError, match="provocada"):
        client.post("/pedidos", json=CAPPUCCINO)
    monkeypatch.undo()
    assert retrato(uow_factory) == antes


def test_order_keeps_charged_price(client, uow_factory):
    """D-4b: o pedido guarda o preço cobrado; mudar o preço depois não o altera."""
    gravar(uow_factory, credito_centavos=1000)
    client.post("/pedidos", json=CAPPUCCINO)
    with uow_factory() as uow:
        uow.precos.set(4, 900)
    with uow_factory() as uow:
        assert uow.pedidos.get(1).preco_centavos == 650


def test_openapi_documents_create_order(client):
    operacao = client.get("/openapi.json").json()["paths"]["/pedidos"]["post"]
    assert {"201", "400", "402", "404", "409", "503"} <= set(operacao["responses"])
