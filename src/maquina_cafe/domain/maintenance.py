"""Manutenção da máquina (RN08, RN07 na saída, D-4f; contrato C-14)."""

from dataclasses import replace

from maquina_cafe.domain.machine import LIMITE_PREPAROS_LIMPEZA, Maquina, limpeza_pendente
from maquina_cafe.domain.state import EventoMaquina, transicionar

__all__ = [
    "LIMITE_PREPAROS_LIMPEZA",
    "entrar_manutencao",
    "limpeza_pendente",
    "registrar_limpeza",
    "sair_manutencao",
]


def entrar_manutencao(maquina: Maquina) -> Maquina:
    """Só de PRONTA ou AGUARDANDO_LIMPEZA; senão ``EstadoInvalidoError`` (RN08, D-4f)."""
    return replace(maquina, estado=transicionar(maquina.estado, EventoMaquina.ENTRAR_MANUTENCAO))


def sair_manutencao(maquina: Maquina) -> Maquina:
    """Só de MANUTENCAO; vai a PRONTA ou, com limpeza pendente, a AGUARDANDO_LIMPEZA (RN08)."""
    destino = transicionar(
        maquina.estado, EventoMaquina.SAIR_MANUTENCAO, limpeza_pendente=limpeza_pendente(maquina)
    )
    return replace(maquina, estado=destino)


def registrar_limpeza(maquina: Maquina) -> Maquina:
    """RN07: só em MANUTENCAO (``EstadoInvalidoError``); zera o contador, sem mudar o estado."""
    estado = transicionar(maquina.estado, EventoMaquina.LIMPEZA_REGISTRADA)
    return replace(maquina, estado=estado, preparos_desde_limpeza=0)
