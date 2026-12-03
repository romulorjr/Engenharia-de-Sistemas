"""RN02, RN03, RN04, RN05, D-4b, D-Q8 (#9): aceitação do pedido no domínio."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from maquina_cafe.domain.catalog import obter_receita
from maquina_cafe.domain.errors import (
    EstoqueInsuficienteError,
    MaquinaOcupadaError,
    PedidoNaoCancelavelError,
    SaldoInsuficienteError,
)
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.order import (
    StatusPedido,
    aceitar_pedido,
    arredondar_para_cima_no_segundo,
    truncar_no_segundo,
)
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque

AGORA = datetime(2026, 11, 30, 17, 0, tzinfo=UTC)
CHEIO = dict(CAPACIDADES)
CAPPUCCINO = obter_receita(4)


def maquina(credito: int = 1000, estado: EstadoMaquina = EstadoMaquina.PRONTA):
    return replace(MAQUINA_INICIAL, credito_centavos=credito, estado=estado)


def test_accept_order_pdf_example():
    """R$ 10,00, cappuccino (6,50) com 2 açúcares: crédito 3,50, estoque descontado, PREPARANDO."""
    aceite = aceitar_pedido(maquina(1000), CHEIO, CAPPUCCINO, 2, 650, AGORA)
    assert aceite.maquina == maquina(350, EstadoMaquina.PREPARANDO)
    assert {item: CHEIO[item] - q for item, q in aceite.estoque.items()} == {
        ItemEstoque.AGUA: 40,
        ItemEstoque.CAFE: 8,
        ItemEstoque.LEITE: 100,
        ItemEstoque.CHOCOLATE: 5,
        ItemEstoque.ACUCAR: 10,
        ItemEstoque.COPOS: 1,
    }
    pedido = aceite.pedido
    assert (pedido.id, pedido.produto_id, pedido.acucar, pedido.preco_centavos) == (None, 4, 2, 650)
    assert pedido.status is StatusPedido.EM_PREPARO
    assert (pedido.criado_em, pedido.previsao_termino) == (AGORA, AGORA + timedelta(seconds=12))
    assert (pedido.concluido_em, pedido.cancelado_em) == (None, None)


def test_accept_order_check_order():
    """ADR 0003 item 6: estado → crédito → estoque."""
    sem_estoque = {**CHEIO, ItemEstoque.COPOS: 0}
    with pytest.raises(MaquinaOcupadaError):
        aceitar_pedido(maquina(0, EstadoMaquina.PREPARANDO), sem_estoque, CAPPUCCINO, 0, 650, AGORA)
    with pytest.raises(SaldoInsuficienteError):
        aceitar_pedido(maquina(0), sem_estoque, CAPPUCCINO, 0, 650, AGORA)
    with pytest.raises(EstoqueInsuficienteError):
        aceitar_pedido(maquina(1000), sem_estoque, CAPPUCCINO, 0, 650, AGORA)


def test_accept_order_credit_boundary():
    """Crédito igual ao preço é aceito e zera o saldo; 1 centavo a menos é recusado."""
    assert (
        aceitar_pedido(maquina(650), CHEIO, CAPPUCCINO, 0, 650, AGORA).maquina.credito_centavos == 0
    )
    with pytest.raises(SaldoInsuficienteError) as erro:
        aceitar_pedido(maquina(649), CHEIO, CAPPUCCINO, 0, 650, AGORA)
    assert erro.value.mensagem == "Crédito de R$ 6,49 não cobre o preço de R$ 6,50."


@pytest.mark.parametrize("item", list(ItemEstoque))
def test_accept_order_stock_boundaries(item):
    """Com 3 açúcares (15 g) e 1 copo: quantidade exata aceita; uma unidade a menos, recusada."""
    receita = obter_receita(4)
    exigido = {**receita.ingredientes, ItemEstoque.ACUCAR: 15, ItemEstoque.COPOS: 1}[item]
    aceite = aceitar_pedido(maquina(), {**CHEIO, item: exigido}, receita, 3, 650, AGORA)
    assert aceite.estoque[item] == 0
    with pytest.raises(EstoqueInsuficienteError):
        aceitar_pedido(maquina(), {**CHEIO, item: exigido - 1}, receita, 3, 650, AGORA)


def test_order_times_are_whole_seconds():
    """17:00:00.400 + 12 s → criado 17:00:00, previsão 17:00:13; instante exato não arredonda."""
    agora = AGORA + timedelta(milliseconds=400)
    pedido = aceitar_pedido(maquina(), CHEIO, CAPPUCCINO, 0, 650, agora).pedido
    assert pedido.criado_em == AGORA
    assert pedido.previsao_termino == AGORA + timedelta(seconds=13)
    assert arredondar_para_cima_no_segundo(AGORA) == AGORA
    assert truncar_no_segundo(agora) == AGORA


def test_order_times_require_timezone():
    for funcao in (truncar_no_segundo, arredondar_para_cima_no_segundo):
        with pytest.raises(ValueError, match="fuso"):
            funcao(datetime(2026, 11, 30, 17, 0))


def test_pedido_concluir_and_cancelar():
    pedido = aceitar_pedido(maquina(), CHEIO, CAPPUCCINO, 0, 650, AGORA).pedido
    concluido = pedido.concluir()
    assert (concluido.status, concluido.concluido_em) == (
        StatusPedido.CONCLUIDO,
        pedido.previsao_termino,
    )
    cancelado = pedido.cancelar(AGORA + timedelta(seconds=5, milliseconds=700))
    assert (cancelado.status, cancelado.cancelado_em) == (
        StatusPedido.CANCELADO,
        AGORA + timedelta(seconds=5),
    )
    for terminado in (concluido, cancelado):
        with pytest.raises(PedidoNaoCancelavelError):
            terminado.cancelar(AGORA)
        with pytest.raises(ValueError, match="em preparo"):
            terminado.concluir()
