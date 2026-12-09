"""RN05, D-Q8 (#11): cancelamento no domínio."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from maquina_cafe.domain.catalog import obter_receita
from maquina_cafe.domain.errors import PedidoNaoCancelavelError
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.order import StatusPedido, aceitar_pedido, cancelar_pedido
from maquina_cafe.domain.stock import CAPACIDADES

AGORA = datetime(2026, 11, 30, 17, 0, tzinfo=UTC)


@pytest.fixture
def aceite():
    maquina = replace(MAQUINA_INICIAL, credito_centavos=1000, preparos_desde_limpeza=3)
    return aceitar_pedido(maquina, dict(CAPACIDADES), obter_receita(4), 2, 650, AGORA)


def test_cancel_domain_refunds_price(aceite):
    """Crédito 350 + preço 650 = 1000; PRONTA; CANCELADO no instante truncado; contador igual."""
    resultado = cancelar_pedido(aceite.maquina, aceite.pedido, AGORA + timedelta(seconds=5.7))
    assert resultado.maquina == replace(
        MAQUINA_INICIAL, credito_centavos=1000, preparos_desde_limpeza=3
    )
    assert resultado.maquina.estado is EstadoMaquina.PRONTA
    assert resultado.pedido.status is StatusPedido.CANCELADO
    assert resultado.pedido.cancelado_em == AGORA + timedelta(seconds=5)


def test_cancel_domain_rejects_finished_orders(aceite):
    for terminado in (aceite.pedido.concluir(), aceite.pedido.cancelar(AGORA)):
        with pytest.raises(PedidoNaoCancelavelError):
            cancelar_pedido(aceite.maquina, terminado, AGORA)
