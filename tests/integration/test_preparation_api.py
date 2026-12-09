"""RN04, ADR 0003 item 5 (#10): GET /pedidos/{id} e conclusão do preparo via HTTP.

Relógio falso: início em 30/11/2026 17:00:00 UTC; cappuccino de 12 s termina em 17:00:12.
Nenhum teste espera tempo real (ADR 0006).
"""

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.order import StatusPedido
from maquina_cafe.persistence.repositories import SqlAlchemyMaquinaRepository


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def contador(uow_factory) -> int:
    with uow_factory() as uow:
        return uow.maquina.get().preparos_desde_limpeza


@pytest.fixture
def pedido(client, uow_factory) -> int:
    gravar(uow_factory, credito_centavos=2000)
    resposta = client.post("/pedidos", json={"produtoId": 4, "acucar": 2})
    assert resposta.status_code == 201
    return resposta.json()["id"]


def test_get_order_status_follows_clock(client, clock, pedido):
    """+11 s: EM_PREPARO; +12 s: CONCLUIDO, com os seis campos (exemplo 5 do PDF)."""
    clock.advance(11)
    assert client.get(f"/pedidos/{pedido}").json()["status"] == "EM_PREPARO"
    clock.advance(1)
    resposta = client.get(f"/pedidos/{pedido}")
    assert resposta.status_code == 200
    assert resposta.content == (
        b'{"id":1,"produto":"Cappuccino","acucar":2,"status":"CONCLUIDO","preco":6.50,'
        b'"previsaoTermino":"2026-11-30T14:00:12-03:00"}'
    )


def test_repeated_reads_count_completion_once(client, clock, uow_factory, pedido):
    clock.advance(12)
    for _ in range(3):
        client.get(f"/pedidos/{pedido}")
    client.get("/status")
    assert contador(uow_factory) == 1


def test_completion_after_restart(settings, clock, client, pedido):
    """Aplicação nova no mesmo banco, depois da previsão: conclui uma vez."""
    clock.advance(30)
    with TestClient(create_app(settings, clock=clock)) as outro:
        assert outro.get(f"/pedidos/{pedido}").json()["status"] == "CONCLUIDO"
        assert outro.get("/status").json()["estado"] == "PRONTA"
    with outro.app.state.unit_of_work_factory() as uow:
        assert uow.maquina.get().preparos_desde_limpeza == 1


def test_new_order_after_deadline_is_accepted(client, clock, uow_factory, pedido):
    """Sem consulta antes, um pedido feito depois da previsão é aceito (não MAQUINA_OCUPADA)."""
    clock.advance(12)
    assert client.post("/pedidos", json={"produtoId": 1, "acucar": 0}).status_code == 201
    with uow_factory() as uow:
        assert uow.pedidos.get(pedido).status is StatusPedido.CONCLUIDO
        assert uow.maquina.get().preparos_desde_limpeza == 1


def test_status_after_deadline_is_pronta(client, clock, pedido):
    clock.advance(11)
    assert client.get("/status").json()["estado"] == "PREPARANDO"
    clock.advance(1)
    assert client.get("/status").json()["estado"] == "PRONTA"


def test_cancelled_order_is_not_concluded(client, clock, uow_factory, pedido):
    """Pedido CANCELADO e máquina PRONTA: depois da previsão, o contador continua 0."""
    with uow_factory() as uow:
        uow.pedidos.save(uow.pedidos.get(pedido).cancelar(clock.now()))
        uow.maquina.save(replace(uow.maquina.get(), estado=EstadoMaquina.PRONTA))
    clock.advance(30)
    assert client.get(f"/pedidos/{pedido}").json()["status"] == "CANCELADO"
    assert contador(uow_factory) == 0


def test_completion_is_atomic(client, clock, uow_factory, pedido, monkeypatch):
    """Falha ao gravar a máquina depois do pedido: pedido continua EM_PREPARO, contador 0."""

    def falhar(self, maquina):
        raise RuntimeError("falha provocada pelo teste")

    clock.advance(12)
    monkeypatch.setattr(SqlAlchemyMaquinaRepository, "save", falhar)
    with pytest.raises(RuntimeError, match="provocada"):
        client.get(f"/pedidos/{pedido}")
    monkeypatch.undo()
    with uow_factory() as uow:
        assert uow.pedidos.get(pedido).status is StatusPedido.EM_PREPARO
        assert uow.maquina.get().preparos_desde_limpeza == 0


def test_get_unknown_order(client):
    resposta = client.get("/pedidos/99")
    assert (resposta.status_code, resposta.json()) == (
        404,
        {"erro": "PEDIDO_NAO_ENCONTRADO", "mensagem": "Pedido não encontrado."},
    )
    invalido = client.get("/pedidos/abc")
    assert invalido.status_code == 400
    assert invalido.json()["detalhes"] == [{"campo": "id", "motivo": "TIPO_INVALIDO"}]


def test_openapi_documents_get_order(client):
    operacao = client.get("/openapi.json").json()["paths"]["/pedidos/{id}"]["get"]
    assert {"200", "400", "404"} <= set(operacao["responses"])
