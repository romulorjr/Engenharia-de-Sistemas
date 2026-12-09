"""ENG-PERSIST, RN03, RN04, ADR 0002 (#19): o que sobrevive a um reinício da API.

Cada "reinício" é uma aplicação nova (``create_app``) sobre o mesmo arquivo SQLite, com o
mesmo relógio falso.
"""

from collections.abc import Iterator
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api.app import create_app
from maquina_cafe.persistence.orders import SqlAlchemyPedidoRepository


@pytest.fixture
def reiniciar(settings, clock):
    @contextmanager
    def aplicacao() -> Iterator[TestClient]:
        with TestClient(create_app(settings, clock=clock)) as cliente:
            yield cliente

    return aplicacao


def login(cliente, settings) -> dict[str, str]:
    corpo = {"usuario": settings.operador_usuario, "senha": settings.operador_senha}
    return {
        "Authorization": f"Bearer {cliente.post('/operador/login', json=corpo).json()['token']}"
    }


def foto(cliente, settings) -> tuple:
    cabecalho = login(cliente, settings)
    return (
        cliente.get("/status").json(),
        cliente.get("/operador/estoque", headers=cabecalho).json(),
        cliente.get("/produtos").json(),
    )


def test_restart_recovery(reiniciar, settings, clock):
    with reiniciar() as api:
        api.post("/credito", json={"valor": 20.00})
        pedido = api.post("/pedidos", json={"produtoId": 4, "acucar": 2}).json()["id"]
        clock.advance(12)
        cabecalho = login(api, settings)
        api.put("/operador/produtos/1/preco", json={"preco": 4.25}, headers=cabecalho)
        api.post("/operador/manutencao", json={"acao": "ENTRAR"}, headers=cabecalho)
        antes, detalhe = foto(api, settings), api.get(f"/pedidos/{pedido}").json()
    with reiniciar() as api:
        assert foto(api, settings) == antes
        assert api.get(f"/pedidos/{pedido}").json() == detalhe
    assert antes[0] == {"estado": "MANUTENCAO", "credito": 13.5}
    assert detalhe["status"] == "CONCLUIDO"


def test_restart_during_preparation_keeps_order_preparing(reiniciar, clock):
    with reiniciar() as api:
        api.post("/credito", json={"valor": 20.00})
        pedido = api.post("/pedidos", json={"produtoId": 4, "acucar": 0}).json()["id"]
    clock.advance(5)
    with reiniciar() as api:
        assert api.get(f"/pedidos/{pedido}").json()["status"] == "EM_PREPARO"
        assert api.get("/status").json()["estado"] == "PREPARANDO"
        assert api.post("/pedidos", json={"produtoId": 1, "acucar": 0}).status_code == 409


def test_restart_after_deadline_concludes_once(reiniciar, settings, clock):
    with reiniciar() as api:
        api.post("/credito", json={"valor": 10.00})
        pedido = api.post("/pedidos", json={"produtoId": 4, "acucar": 2}).json()["id"]
        estoque_aceito = foto(api, settings)[1]
    clock.advance(30)
    for _ in range(2):
        with reiniciar() as api:
            for _ in range(3):
                assert api.get(f"/pedidos/{pedido}").json()["status"] == "CONCLUIDO"
            assert foto(api, settings)[1] == estoque_aceito
            with api.app.state.unit_of_work_factory() as uow:
                assert uow.maquina.get().preparos_desde_limpeza == 1


def test_cancel_after_restart_refunds_once(reiniciar, clock):
    with reiniciar() as api:
        api.post("/credito", json={"valor": 10.00})
        pedido = api.post("/pedidos", json={"produtoId": 4, "acucar": 0}).json()["id"]
    clock.advance(5)
    with reiniciar() as api:
        assert api.post(f"/pedidos/{pedido}/cancelar").json()["credito"] == 10.0
    with reiniciar() as api:
        assert api.post(f"/pedidos/{pedido}/cancelar").status_code == 409
        assert api.get("/status").json() == {"estado": "PRONTA", "credito": 10.0}


def test_failed_order_then_restart_leaves_nothing(reiniciar, settings, monkeypatch):
    def falhar(self, pedido):
        raise RuntimeError("falha provocada pelo teste")

    with reiniciar() as api:
        api.post("/credito", json={"valor": 10.00})
        antes = foto(api, settings)
        monkeypatch.setattr(SqlAlchemyPedidoRepository, "add", falhar)
        with pytest.raises(RuntimeError, match="provocada"):
            api.post("/pedidos", json={"produtoId": 4, "acucar": 2})
        monkeypatch.undo()
    with reiniciar() as api:
        assert foto(api, settings) == antes
        assert api.get("/pedidos/1").status_code == 404
