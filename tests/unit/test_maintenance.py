"""RN08, RN07, D-4f (#13): entrar e sair da manutenção."""

from dataclasses import replace

import pytest

from maquina_cafe.domain.errors import EstadoInvalidoError
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.maintenance import (
    LIMITE_PREPAROS_LIMPEZA,
    entrar_manutencao,
    limpeza_pendente,
    registrar_limpeza,
    sair_manutencao,
)

E = EstadoMaquina


def maquina(estado: EstadoMaquina, contador: int = 0):
    return replace(
        MAQUINA_INICIAL, estado=estado, credito_centavos=250, preparos_desde_limpeza=contador
    )


@pytest.mark.parametrize("estado", [E.PRONTA, E.AGUARDANDO_LIMPEZA])
def test_enter_maintenance_from_allowed_states(estado):
    """PRONTA e AGUARDANDO_LIMPEZA passam a MANUTENCAO; crédito e contador iguais."""
    assert entrar_manutencao(maquina(estado, 30)) == maquina(E.MANUTENCAO, 30)


@pytest.mark.parametrize("estado", [E.PREPARANDO, E.MANUTENCAO])
def test_enter_maintenance_rejected(estado):
    with pytest.raises(EstadoInvalidoError):
        entrar_manutencao(maquina(estado))


@pytest.mark.parametrize(
    ("contador", "destino"),
    [(0, E.PRONTA), (29, E.PRONTA), (30, E.AGUARDANDO_LIMPEZA), (31, E.AGUARDANDO_LIMPEZA)],
)
def test_exit_maintenance_preserves_pending_cleaning(contador, destino):
    assert sair_manutencao(maquina(E.MANUTENCAO, contador)) == maquina(destino, contador)


@pytest.mark.parametrize("estado", [E.PRONTA, E.PREPARANDO, E.AGUARDANDO_LIMPEZA])
def test_exit_maintenance_rejected_outside_maintenance(estado):
    with pytest.raises(EstadoInvalidoError):
        sair_manutencao(maquina(estado))


def test_limpeza_pendente_boundary():
    assert LIMITE_PREPAROS_LIMPEZA == 30
    assert not limpeza_pendente(maquina(E.PRONTA, 29))
    assert limpeza_pendente(maquina(E.PRONTA, 30))


def test_register_cleaning_in_maintenance():
    assert registrar_limpeza(maquina(E.MANUTENCAO, 30)) == maquina(E.MANUTENCAO, 0)


@pytest.mark.parametrize("estado", [E.PRONTA, E.PREPARANDO, E.AGUARDANDO_LIMPEZA])
def test_register_cleaning_rejected_outside_maintenance(estado):
    with pytest.raises(EstadoInvalidoError):
        registrar_limpeza(maquina(estado, 30))
