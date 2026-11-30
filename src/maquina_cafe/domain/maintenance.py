"""Manutenção da máquina (RN08, RN07 na saída, D-4f; contrato C-14)."""

from dataclasses import replace

from maquina_cafe.domain.machine import Maquina
from maquina_cafe.domain.state import EventoMaquina, transicionar

LIMITE_PREPAROS_LIMPEZA = 30
"""RN07: a cada 30 preparos concluídos desde a última limpeza, a limpeza é obrigatória."""


def limpeza_pendente(maquina: Maquina) -> bool:
    return maquina.preparos_desde_limpeza >= LIMITE_PREPAROS_LIMPEZA


def entrar_manutencao(maquina: Maquina) -> Maquina:
    """Só de PRONTA ou AGUARDANDO_LIMPEZA; senão ``EstadoInvalidoError`` (RN08, D-4f)."""
    return replace(maquina, estado=transicionar(maquina.estado, EventoMaquina.ENTRAR_MANUTENCAO))


def sair_manutencao(maquina: Maquina) -> Maquina:
    """Só de MANUTENCAO; vai a PRONTA ou, com limpeza pendente, a AGUARDANDO_LIMPEZA (RN08)."""
    destino = transicionar(
        maquina.estado, EventoMaquina.SAIR_MANUTENCAO, limpeza_pendente=limpeza_pendente(maquina)
    )
    return replace(maquina, estado=destino)
