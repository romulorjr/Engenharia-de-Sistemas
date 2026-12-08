"""RN04, ADR 0003 item 5 (#10): conclusão do preparo vencido, uma única vez."""

from dataclasses import replace
from datetime import timedelta

import pytest

from maquina_cafe.domain.catalog import obter_receita
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.order import StatusPedido, aceitar_pedido
from maquina_cafe.services.preparation import atualizar_preparo


@pytest.fixture
def em_preparo(memory_uow, clock):
    """Cappuccino (12 s) aceito no instante inicial do relógio de teste."""
    maquina = replace(memory_uow.maquina.get(), credito_centavos=1000)
    aceite = aceitar_pedido(
        maquina, memory_uow.estoque.get_all(), obter_receita(4), 2, 650, clock.now()
    )
    memory_uow.maquina.save(aceite.maquina)
    memory_uow.maquina.gravacoes = 0
    return memory_uow.pedidos.add(aceite.pedido)


def test_update_before_deadline_keeps_preparing(memory_uow, clock, em_preparo):
    clock.advance(11)
    maquina = atualizar_preparo(memory_uow, clock.now())
    assert maquina.estado is EstadoMaquina.PREPARANDO
    assert memory_uow.pedidos.get(1).status is StatusPedido.EM_PREPARO
    assert (memory_uow.maquina.gravacoes, memory_uow.pedidos.gravacoes) == (0, 0)


def test_update_at_deadline_concludes(memory_uow, clock, em_preparo):
    clock.advance(12)
    maquina = atualizar_preparo(memory_uow, clock.now())
    assert (maquina.estado, maquina.preparos_desde_limpeza) == (EstadoMaquina.PRONTA, 1)
    concluido = memory_uow.pedidos.get(1)
    assert concluido.status is StatusPedido.CONCLUIDO
    assert concluido.concluido_em == em_preparo.previsao_termino
    assert memory_uow.maquina.get() == maquina


def test_update_is_idempotent(memory_uow, clock, em_preparo):
    clock.advance(30)
    for _ in range(3):
        atualizar_preparo(memory_uow, clock.now())
    assert memory_uow.maquina.get().preparos_desde_limpeza == 1
    assert memory_uow.pedidos.gravacoes == 1


@pytest.mark.parametrize(
    "estado", [EstadoMaquina.PRONTA, EstadoMaquina.MANUTENCAO, EstadoMaquina.AGUARDANDO_LIMPEZA]
)
def test_update_outside_preparing_does_nothing(memory_uow, clock, estado):
    memory_uow.maquina.save(replace(memory_uow.maquina.get(), estado=estado))
    memory_uow.maquina.gravacoes = 0
    assert atualizar_preparo(memory_uow, clock.now() + timedelta(hours=1)).estado is estado
    assert memory_uow.maquina.gravacoes == 0


def test_update_preparing_without_order_raises(memory_uow, clock):
    memory_uow.maquina.save(replace(memory_uow.maquina.get(), estado=EstadoMaquina.PREPARANDO))
    with pytest.raises(RuntimeError, match="sem pedido"):
        atualizar_preparo(memory_uow, clock.now())
