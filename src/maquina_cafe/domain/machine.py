"""Estado persistente da máquina (#4): estado, crédito e contador de preparos.

As transições entre estados ficam na #9 (``domain/state.py``); aqui só os valores.
"""

from dataclasses import dataclass
from enum import StrEnum


class EstadoMaquina(StrEnum):
    """Os quatro estados da máquina definidos no PDF."""

    PRONTA = "PRONTA"
    PREPARANDO = "PREPARANDO"
    AGUARDANDO_LIMPEZA = "AGUARDANDO_LIMPEZA"
    MANUTENCAO = "MANUTENCAO"


@dataclass(frozen=True)
class Maquina:
    """Retrato imutável da máquina. Crédito em centavos (ADR 0005)."""

    estado: EstadoMaquina
    credito_centavos: int
    preparos_desde_limpeza: int


MAQUINA_INICIAL = Maquina(EstadoMaquina.PRONTA, 0, 0)
