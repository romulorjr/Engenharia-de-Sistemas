"""Itens, capacidades e limiares de alerta do estoque (EST01; #4 e #6)."""

from collections.abc import Mapping
from enum import StrEnum
from types import MappingProxyType


class ItemEstoque(StrEnum):
    """Itens do estoque; os valores são os nomes do exemplo 9 do PDF."""

    AGUA = "agua"
    CAFE = "cafe"
    LEITE = "leite"
    CHOCOLATE = "chocolate"
    ACUCAR = "acucar"
    COPOS = "copos"


CAPACIDADES: Mapping[ItemEstoque, int] = MappingProxyType(
    {
        ItemEstoque.AGUA: 2000,  # ml
        ItemEstoque.CAFE: 500,  # g
        ItemEstoque.LEITE: 1000,  # ml
        ItemEstoque.CHOCOLATE: 400,  # g
        ItemEstoque.ACUCAR: 300,  # g
        ItemEstoque.COPOS: 50,  # unidades
    }
)
"""Capacidade máxima de cada reservatório (EST01). Também é o estoque inicial."""

LIMIARES_ALERTA: Mapping[ItemEstoque, int] = MappingProxyType(
    {
        ItemEstoque.AGUA: 400,
        ItemEstoque.CAFE: 100,
        ItemEstoque.LEITE: 200,
        ItemEstoque.CHOCOLATE: 80,
        ItemEstoque.ACUCAR: 60,
        ItemEstoque.COPOS: 10,
    }
)
"""Alerta de nível baixo do EST01 (#6)."""


def nivel_baixo(item: ItemEstoque, quantidade: int) -> bool:
    """EST01: alerta só estritamente abaixo do limiar; no limiar exato, não."""
    return quantidade < LIMIARES_ALERTA[item]
