"""Itens e capacidades do estoque (EST01, #4). Limiares de alerta entram na #6."""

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
