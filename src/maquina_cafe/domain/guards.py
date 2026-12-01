"""Guarda das operações do cliente (D-4a, ADR 0003; contrato C-09).

Crédito e pedido só com a máquina PRONTA. Cada outro estado tem o seu erro do
cliente (409 ou 503); o operador no estado errado recebe ``EstadoInvalidoError``
pela tabela de transições, não por aqui.
"""

from maquina_cafe.domain.errors import (
    DomainError,
    LimpezaPendenteError,
    MaquinaEmManutencaoError,
    MaquinaOcupadaError,
)
from maquina_cafe.domain.machine import EstadoMaquina

_ERRO_DO_CLIENTE: dict[EstadoMaquina, type[DomainError]] = {
    EstadoMaquina.PREPARANDO: MaquinaOcupadaError,
    EstadoMaquina.MANUTENCAO: MaquinaEmManutencaoError,
    EstadoMaquina.AGUARDANDO_LIMPEZA: LimpezaPendenteError,
}


def exigir_pronta(estado: EstadoMaquina) -> None:
    """Nada em PRONTA; nos outros estados, a exceção que o cliente recebe."""
    erro = _ERRO_DO_CLIENTE.get(estado)
    if erro is not None:
        raise erro()
