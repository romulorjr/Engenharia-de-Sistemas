"""RN09, EST01, D-4f (#14): reabastecer só em manutenção e até a capacidade."""

from dataclasses import replace

import pytest

from maquina_cafe.domain.errors import CapacidadeExcedidaError, EstadoInvalidoError
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina
from maquina_cafe.domain.refill import NOMES, reabastecer
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque

EM_MANUTENCAO = replace(MAQUINA_INICIAL, estado=EstadoMaquina.MANUTENCAO)


def test_refill_adds_quantity_in_maintenance():
    assert reabastecer(EM_MANUTENCAO, ItemEstoque.CAFE, 492, 8) == 500


@pytest.mark.parametrize("item", list(ItemEstoque))
def test_refill_capacity_boundaries(item):
    """Atual + quantidade = capacidade é aceito; 1 acima é recusado inteiro, com os números."""
    capacidade = CAPACIDADES[item]
    assert reabastecer(EM_MANUTENCAO, item, capacidade - 10, 10) == capacidade
    with pytest.raises(CapacidadeExcedidaError) as erro:
        reabastecer(EM_MANUTENCAO, item, capacidade - 10, 11)
    nome, unidade = NOMES[item]
    assert erro.value.mensagem == (
        "A reposição ultrapassa a capacidade do reservatório: "
        f"{nome} {capacidade - 10} + 11 > {capacidade} {unidade}."
    )


@pytest.mark.parametrize(
    "estado", [EstadoMaquina.PRONTA, EstadoMaquina.PREPARANDO, EstadoMaquina.AGUARDANDO_LIMPEZA]
)
def test_refill_rejected_outside_maintenance(estado):
    with pytest.raises(EstadoInvalidoError):
        reabastecer(replace(MAQUINA_INICIAL, estado=estado), ItemEstoque.LEITE, 100, 50)


def test_refill_checks_state_before_capacity():
    with pytest.raises(EstadoInvalidoError):
        reabastecer(MAQUINA_INICIAL, ItemEstoque.COPOS, 50, 1)


@pytest.mark.parametrize("quantidade", [0, -1])
def test_refill_rejects_non_positive_quantity(quantidade):
    with pytest.raises(ValueError, match="positiva"):
        reabastecer(EM_MANUTENCAO, ItemEstoque.AGUA, 0, quantidade)
