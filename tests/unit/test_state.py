"""ADR 0008, RN04, RN05, RN07, RN08 (#9): tabela de transições da máquina."""

import itertools
from dataclasses import replace

import pytest

from maquina_cafe.domain.errors import EstadoInvalidoError
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.state import (
    TRANSICOES,
    EventoMaquina,
    estado_apos_conclusao,
    transicionar,
)

E, V = EstadoMaquina, EventoMaquina

# (estado, evento): (destino, destino com limpeza pendente) — tabela do design da #9
ESPERADO = {
    (E.PRONTA, V.PEDIDO_ACEITO): (E.PREPARANDO, E.PREPARANDO),
    (E.PREPARANDO, V.PREPARO_CONCLUIDO): (E.PRONTA, E.AGUARDANDO_LIMPEZA),
    (E.PREPARANDO, V.PEDIDO_CANCELADO): (E.PRONTA, E.PRONTA),
    (E.PRONTA, V.ENTRAR_MANUTENCAO): (E.MANUTENCAO, E.MANUTENCAO),
    (E.AGUARDANDO_LIMPEZA, V.ENTRAR_MANUTENCAO): (E.MANUTENCAO, E.MANUTENCAO),
    (E.MANUTENCAO, V.SAIR_MANUTENCAO): (E.PRONTA, E.AGUARDANDO_LIMPEZA),
    (E.MANUTENCAO, V.LIMPEZA_REGISTRADA): (E.MANUTENCAO, E.MANUTENCAO),
}
INVALIDOS = [par for par in itertools.product(E, V) if par not in ESPERADO]


@pytest.mark.parametrize(("par", "destinos"), ESPERADO.items(), ids=lambda x: str(x))
def test_transition_table(par, destinos):
    """Os sete pares levam ao destino documentado, sem e com limpeza pendente."""
    estado, evento = par
    assert transicionar(estado, evento) == destinos[0]
    assert transicionar(estado, evento, limpeza_pendente=True) == destinos[1]


def test_table_has_exactly_the_documented_pairs():
    assert dict(TRANSICOES) == {par: destinos[0] for par, destinos in ESPERADO.items()}
    assert len(INVALIDOS) == 17


@pytest.mark.parametrize(("estado", "evento"), INVALIDOS, ids=lambda x: str(x))
@pytest.mark.parametrize("pendente", [False, True])
def test_invalid_transitions_raise(estado, evento, pendente):
    """Os 17 pares fora da tabela lançam ESTADO_INVALIDO, com ou sem limpeza pendente."""
    with pytest.raises(EstadoInvalidoError):
        transicionar(estado, evento, limpeza_pendente=pendente)


@pytest.mark.parametrize("contador", [1, 29, 30, 31])
def test_estado_apos_conclusao_returns_pronta(contador):
    """Onda 2: a conclusão sempre devolve PRONTA; RN07 entra na [P15] (#37)."""
    maquina = replace(MAQUINA_INICIAL, estado=E.PREPARANDO, preparos_desde_limpeza=contador)
    assert estado_apos_conclusao(maquina) == E.PRONTA


def test_estado_apos_conclusao_requires_preparing():
    with pytest.raises(EstadoInvalidoError):
        estado_apos_conclusao(MAQUINA_INICIAL)
