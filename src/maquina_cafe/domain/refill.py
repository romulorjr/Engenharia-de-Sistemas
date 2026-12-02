"""Reabastecimento dos reservatórios (RN09, EST01, D-4f; #14)."""

from types import MappingProxyType

from maquina_cafe.domain.errors import CapacidadeExcedidaError, EstadoInvalidoError
from maquina_cafe.domain.machine import EstadoMaquina, Maquina
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque

NOMES = MappingProxyType(
    {
        ItemEstoque.AGUA: ("água", "ml"),
        ItemEstoque.CAFE: ("café", "g"),
        ItemEstoque.LEITE: ("leite", "ml"),
        ItemEstoque.CHOCOLATE: ("chocolate", "g"),
        ItemEstoque.ACUCAR: ("açúcar", "g"),
        ItemEstoque.COPOS: ("copos", "unidades"),
    }
)
"""Nome e unidade de cada item, para as mensagens."""


def reabastecer(maquina: Maquina, item: ItemEstoque, atual: int, quantidade: int) -> int:
    """Quantidade depois de somar ``quantidade`` ao reservatório ``item``.

    Só em MANUTENCAO (``EstadoInvalidoError``, D-4f); nunca acima da capacidade do
    EST01 (``CapacidadeExcedidaError``, sem reposição parcial). O estado é verificado
    antes da capacidade.
    """
    if quantidade <= 0:
        raise ValueError(f"Quantidade de reposição deve ser positiva: {quantidade}.")
    if maquina.estado is not EstadoMaquina.MANUTENCAO:
        raise EstadoInvalidoError()
    capacidade = CAPACIDADES[item]
    nova = atual + quantidade
    if nova > capacidade:
        nome, unidade = NOMES[item]
        raise CapacidadeExcedidaError(
            "A reposição ultrapassa a capacidade do reservatório: "
            f"{nome} {atual} + {quantidade} > {capacidade} {unidade}."
        )
    return nova
