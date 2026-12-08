"""RN05, D-4b, D-Q8 (#11): POST /pedidos/{id}/cancelar via HTTP.

Relógio falso; cappuccino (12 s, R$ 6,50) com 2 açúcares e crédito R$ 10,00.
"""

from dataclasses import replace

import pytest

from maquina_cafe.domain.order import StatusPedido
from maquina_cafe.persistence.repositories import SqlAlchemyMaquinaRepository


def retrato(uow_factory):
    with uow_factory() as uow:
        return uow.maquina.get(), uow.estoque.get_all()


@pytest.fixture
def pedido(client, uow_factory) -> int:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), credito_centavos=1000))
    resposta = client.post("/pedidos", json={"produtoId": 4, "acucar": 2})
    assert resposta.status_code == 201
    return resposta.json()["id"]


def test_cancel_refunds_price_without_restoring_stock(client, clock, uow_factory, pedido):
    _, estoque_antes = retrato(uow_factory)
    clock.advance(5)
    resposta = client.post(f"/pedidos/{pedido}/cancelar")
    assert resposta.status_code == 200
    assert (
        resposta.content == b'{"id":1,"status":"CANCELADO","valorDevolvido":6.50,"credito":10.00}'
    )
    maquina, estoque = retrato(uow_factory)
    assert (maquina.estado.value, maquina.preparos_desde_limpeza) == ("PRONTA", 0)
    assert estoque == estoque_antes


def test_cancel_uses_charged_price(client, uow_factory, pedido):
    with uow_factory() as uow:
        uow.precos.set(4, 900)
    assert client.post(f"/pedidos/{pedido}/cancelar").json()["valorDevolvido"] == 6.5


def test_cancel_twice_refunds_once(client, pedido):
    client.post(f"/pedidos/{pedido}/cancelar")
    segunda = client.post(f"/pedidos/{pedido}/cancelar")
    assert (segunda.status_code, segunda.json()) == (
        409,
        {"erro": "PEDIDO_NAO_CANCELAVEL", "mensagem": "Só é possível cancelar pedidos em preparo."},
    )
    assert client.get("/status").json()["credito"] == 10.0


def test_cancel_race_with_completion(client, clock, uow_factory, pedido):
    """+11 s: cancelamento aceito. Pedido novo, no instante exato da previsão: 409 e CONCLUIDO.

    A recusa desfaz a transação inteira, inclusive a conclusão; a consulta seguinte conclui
    de novo, uma única vez, com ``concluido_em`` igual à previsão.
    """
    clock.advance(11)
    assert client.post(f"/pedidos/{pedido}/cancelar").status_code == 200
    segundo = client.post("/pedidos", json={"produtoId": 1, "acucar": 0}).json()["id"]
    clock.advance(5)
    assert client.post(f"/pedidos/{segundo}/cancelar").status_code == 409
    assert client.get(f"/pedidos/{segundo}").json()["status"] == "CONCLUIDO"
    with uow_factory() as uow:
        concluido = uow.pedidos.get(segundo)
        assert concluido.concluido_em == concluido.previsao_termino
        assert uow.maquina.get().preparos_desde_limpeza == 1


def test_cancel_after_completion_changes_nothing(client, clock, uow_factory, pedido):
    clock.advance(30)
    client.get("/status")
    antes = retrato(uow_factory)
    assert client.post(f"/pedidos/{pedido}/cancelar").status_code == 409
    assert retrato(uow_factory) == antes
    assert antes[0].credito_centavos == 350


def test_cancel_unknown_order(client):
    assert client.post("/pedidos/99/cancelar").json()["erro"] == "PEDIDO_NAO_ENCONTRADO"
    invalido = client.post("/pedidos/abc/cancelar")
    assert invalido.status_code == 400
    assert invalido.json()["detalhes"] == [{"campo": "id", "motivo": "TIPO_INVALIDO"}]


def test_cancel_rollback_on_midway_failure(client, uow_factory, pedido, monkeypatch):
    """Falha ao gravar a máquina depois do pedido: continua EM_PREPARO e crédito 3,50."""

    def falhar(self, maquina):
        raise RuntimeError("falha provocada pelo teste")

    monkeypatch.setattr(SqlAlchemyMaquinaRepository, "save", falhar)
    with pytest.raises(RuntimeError, match="provocada"):
        client.post(f"/pedidos/{pedido}/cancelar")
    monkeypatch.undo()
    with uow_factory() as uow:
        assert uow.pedidos.get(pedido).status is StatusPedido.EM_PREPARO
        assert uow.maquina.get().credito_centavos == 350


def test_cancelled_order_never_completes(client, clock, uow_factory, pedido):
    client.post(f"/pedidos/{pedido}/cancelar")
    clock.advance(30)
    assert client.get(f"/pedidos/{pedido}").json()["status"] == "CANCELADO"
    with uow_factory() as uow:
        assert uow.maquina.get().preparos_desde_limpeza == 0


def test_refund_never_exceeds_limit(client, uow_factory):
    """D-4b: crédito 50,00, pedido de 6,50, cancelamento → volta a 50,00, nunca acima."""
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), credito_centavos=5000))
    pedido = client.post("/pedidos", json={"produtoId": 4, "acucar": 0}).json()["id"]
    assert client.post(f"/pedidos/{pedido}/cancelar").json()["credito"] == 50.0


def test_openapi_documents_cancel(client):
    operacao = client.get("/openapi.json").json()["paths"]["/pedidos/{id}/cancelar"]["post"]
    assert {"200", "400", "404", "409"} <= set(operacao["responses"])
    assert "não voltam ao estoque" in operacao["description"]
