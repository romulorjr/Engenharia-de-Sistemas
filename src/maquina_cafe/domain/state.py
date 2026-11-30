"""Transições de estado da máquina (ADR 0008, contrato C-10).

Uma tabela com os sete pares (estado, evento) permitidos pelo PDF (RN04, RN05,
RN07, RN08). Par fora da tabela: ``EstadoInvalidoError`` (409 do operador, D-4f).
Operações do cliente chamam ``domain.guards.exigir_pronta`` antes, para devolver os
códigos do cliente (409 ``MAQUINA_OCUPADA``, 503).
"""

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType

from maquina_cafe.domain.errors import EstadoInvalidoError
from maquina_cafe.domain.machine import EstadoMaquina, Maquina, limpeza_pendente


class EventoMaquina(StrEnum):
    PEDIDO_ACEITO = "PEDIDO_ACEITO"
    PREPARO_CONCLUIDO = "PREPARO_CONCLUIDO"
    PEDIDO_CANCELADO = "PEDIDO_CANCELADO"
    ENTRAR_MANUTENCAO = "ENTRAR_MANUTENCAO"
    SAIR_MANUTENCAO = "SAIR_MANUTENCAO"
    LIMPEZA_REGISTRADA = "LIMPEZA_REGISTRADA"


_E, _V = EstadoMaquina, EventoMaquina

TRANSICOES: Mapping[tuple[EstadoMaquina, EventoMaquina], EstadoMaquina] = MappingProxyType(
    {
        (_E.PRONTA, _V.PEDIDO_ACEITO): _E.PREPARANDO,  # RN04
        (_E.PREPARANDO, _V.PREPARO_CONCLUIDO): _E.PRONTA,  # RN04 (RN07 com limpeza pendente)
        (_E.PREPARANDO, _V.PEDIDO_CANCELADO): _E.PRONTA,  # RN05
        (_E.PRONTA, _V.ENTRAR_MANUTENCAO): _E.MANUTENCAO,  # RN08
        (_E.AGUARDANDO_LIMPEZA, _V.ENTRAR_MANUTENCAO): _E.MANUTENCAO,  # RN08
        (_E.MANUTENCAO, _V.SAIR_MANUTENCAO): _E.PRONTA,  # RN08 (RN07 com limpeza pendente)
        (_E.MANUTENCAO, _V.LIMPEZA_REGISTRADA): _E.MANUTENCAO,  # RN07
    }
)

_PENDENTE_VAI_PARA_LIMPEZA = frozenset({_V.PREPARO_CONCLUIDO, _V.SAIR_MANUTENCAO})


def transicionar(
    estado: EstadoMaquina, evento: EventoMaquina, *, limpeza_pendente: bool = False
) -> EstadoMaquina:
    """Destino da tabela. Com ``limpeza_pendente``, concluir um preparo ou sair da
    manutenção leva a AGUARDANDO_LIMPEZA (RN07, RN08). Par ausente: ``EstadoInvalidoError``.
    """
    try:
        destino = TRANSICOES[estado, evento]
    except KeyError:
        raise EstadoInvalidoError() from None
    if limpeza_pendente and evento in _PENDENTE_VAI_PARA_LIMPEZA:
        return _E.AGUARDANDO_LIMPEZA
    return destino


def estado_apos_conclusao(maquina: Maquina) -> EstadoMaquina:
    """Estado depois de concluir um preparo; recebe a máquina com o contador já somado.

    RN07 (#15, #37): na 30ª conclusão desde a última limpeza, AGUARDANDO_LIMPEZA.
    """
    pendente = limpeza_pendente(maquina)
    return transicionar(maquina.estado, _V.PREPARO_CONCLUIDO, limpeza_pendente=pendente)
