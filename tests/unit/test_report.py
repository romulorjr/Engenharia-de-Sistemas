"""RN12, D-4c, D-Q6 (#17): relatório de vendas no domínio."""

from datetime import UTC, datetime, timedelta

import pytest

from maquina_cafe.domain.errors import DadosInvalidosError
from maquina_cafe.domain.order import Pedido, StatusPedido
from maquina_cafe.domain.report import VendaBebida, gerar_relatorio

T0 = datetime(2026, 11, 30, 17, 0, tzinfo=UTC)


def pedido(produto_id: int, preco: int, status=StatusPedido.CONCLUIDO, segundos: int = 0) -> Pedido:
    instante = T0 + timedelta(seconds=segundos)
    return Pedido(
        1,
        produto_id,
        0,
        preco,
        status,
        instante,
        instante,
        concluido_em=instante if status is StatusPedido.CONCLUIDO else None,
        cancelado_em=instante if status is StatusPedido.CANCELADO else None,
    )


def test_report_counts_only_concluded_by_charged_price():
    pedidos = [
        pedido(4, 650),
        pedido(1, 400),
        pedido(4, 650),
        pedido(5, 700, StatusPedido.CANCELADO),
        pedido(2, 450, StatusPedido.EM_PREPARO),
    ]
    relatorio = gerar_relatorio(T0, T0, pedidos)
    assert (relatorio.quantidade_total, relatorio.faturamento_total_centavos) == (3, 1700)
    assert relatorio.por_bebida == (
        VendaBebida(1, "Café expresso", 1, 400),
        VendaBebida(4, "Cappuccino", 2, 1300),
    )


def test_report_period_is_inclusive():
    pedidos = [pedido(1, 400, segundos=s) for s in (-1, 0, 30, 60, 61)]
    relatorio = gerar_relatorio(T0, T0 + timedelta(seconds=60), pedidos)
    assert relatorio.quantidade_total == 3


def test_report_rejects_inverted_period():
    with pytest.raises(DadosInvalidosError) as erro:
        gerar_relatorio(T0 + timedelta(seconds=1), T0, [])
    assert erro.value.mensagem == "O parâmetro 'from' deve ser anterior ou igual a 'to'."
    assert gerar_relatorio(T0, T0, []).quantidade_total == 0
