"""Pedido e aceitação (RN02, RN03, RN04, RN05; contrato C-11).

Instantes sempre com fuso (UTC) e em segundos inteiros: ``criado_em`` truncado,
``previsao_termino`` arredondado para cima (o pedido nunca conclui antes do tempo da
receita), ``concluido_em`` igual à previsão (decisão de 30/11/2026, contrato C-12).
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum

from maquina_cafe.domain.catalog import Receita, consumo
from maquina_cafe.domain.errors import (
    EstoqueInsuficienteError,
    PedidoNaoCancelavelError,
    SaldoInsuficienteError,
)
from maquina_cafe.domain.guards import exigir_pronta
from maquina_cafe.domain.machine import Maquina
from maquina_cafe.domain.state import EventoMaquina, transicionar
from maquina_cafe.domain.stock import ItemEstoque


class StatusPedido(StrEnum):
    EM_PREPARO = "EM_PREPARO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"


def truncar_no_segundo(instante: datetime) -> datetime:
    _exigir_fuso(instante)
    return instante.replace(microsecond=0)


def arredondar_para_cima_no_segundo(instante: datetime) -> datetime:
    _exigir_fuso(instante)
    if instante.microsecond == 0:
        return instante
    return instante.replace(microsecond=0) + timedelta(seconds=1)


def _exigir_fuso(instante: datetime) -> None:
    if instante.utcoffset() is None:
        raise ValueError("Instantes do domínio precisam ter fuso.")


@dataclass(frozen=True)
class Pedido:
    id: int | None  # None até ser gravado
    produto_id: int
    acucar: int
    preco_centavos: int  # preço cobrado (D-4b)
    status: StatusPedido
    criado_em: datetime
    previsao_termino: datetime
    concluido_em: datetime | None = None
    cancelado_em: datetime | None = None

    def concluir(self) -> "Pedido":
        """CONCLUIDO, com ``concluido_em = previsao_termino`` (RN04)."""
        if self.status is not StatusPedido.EM_PREPARO:
            raise ValueError(f"Só um pedido em preparo é concluído (status {self.status}).")
        return replace(self, status=StatusPedido.CONCLUIDO, concluido_em=self.previsao_termino)

    def cancelar(self, agora: datetime) -> "Pedido":
        """CANCELADO (RN05); fora de EM_PREPARO, ``PedidoNaoCancelavelError`` (D-Q8)."""
        if self.status is not StatusPedido.EM_PREPARO:
            raise PedidoNaoCancelavelError()
        return replace(self, status=StatusPedido.CANCELADO, cancelado_em=truncar_no_segundo(agora))


@dataclass(frozen=True)
class AceitePedido:
    maquina: Maquina
    estoque: dict[ItemEstoque, int]
    pedido: Pedido


def aceitar_pedido(
    maquina: Maquina,
    estoque: Mapping[ItemEstoque, int],
    receita: Receita,
    porcoes_acucar: int,
    preco_centavos: int,
    agora: datetime,
) -> AceitePedido:
    """Aceita o pedido ou lança a exceção da primeira regra violada (RN02, ADR 0003 item 6).

    Ordem: estado → crédito → estoque (formato e bebida são verificados antes, na API e
    em ``obter_receita``). Aceito: crédito menos o preço, estoque menos o consumo e
    máquina PREPARANDO (RN03, RN04).
    """
    exigir_pronta(maquina.estado)
    if maquina.credito_centavos < preco_centavos:
        raise SaldoInsuficienteError(maquina.credito_centavos, preco_centavos)
    gasto = consumo(receita, porcoes_acucar)
    if any(estoque.get(item, 0) < quantidade for item, quantidade in gasto.items()):
        raise EstoqueInsuficienteError()
    novo_estoque = {item: q - gasto.get(item, 0) for item, q in estoque.items()}
    nova_maquina = replace(
        maquina,
        estado=transicionar(maquina.estado, EventoMaquina.PEDIDO_ACEITO),
        credito_centavos=maquina.credito_centavos - preco_centavos,
    )
    termino = agora + timedelta(seconds=receita.tempo_preparo_s)
    pedido = Pedido(
        id=None,
        produto_id=receita.id,
        acucar=porcoes_acucar,
        preco_centavos=preco_centavos,
        status=StatusPedido.EM_PREPARO,
        criado_em=truncar_no_segundo(agora),
        previsao_termino=arredondar_para_cima_no_segundo(termino),
    )
    return AceitePedido(nova_maquina, novo_estoque, pedido)


@dataclass(frozen=True)
class CancelamentoPedido:
    maquina: Maquina
    pedido: Pedido


def cancelar_pedido(maquina: Maquina, pedido: Pedido, agora: datetime) -> CancelamentoPedido:
    """RN05: o preço cobrado volta ao crédito, a máquina volta a PRONTA, o estoque não muda.

    ``PedidoNaoCancelavelError`` se o pedido não estiver EM_PREPARO (D-Q8). Pelo D-4b, a
    soma nunca passa de R$ 50,00: o saldo só diminui enquanto o pedido está em preparo.
    """
    cancelado = pedido.cancelar(agora)
    nova = replace(
        maquina,
        estado=transicionar(maquina.estado, EventoMaquina.PEDIDO_CANCELADO),
        credito_centavos=maquina.credito_centavos + pedido.preco_centavos,
    )
    return CancelamentoPedido(nova, cancelado)
