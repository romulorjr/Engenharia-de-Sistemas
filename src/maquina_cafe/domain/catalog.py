"""Cardápio do PDF (CAT01, #5): receitas, tempos, preços iniciais e disponibilidade.

Nomes, receitas e tempos são constantes (resposta 2 da spec da #4); o preço
vigente fica no banco e pode mudar (RN10, #16). Contrato C-08.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from maquina_cafe.domain.errors import DadosInvalidosError, ProdutoNaoEncontradoError
from maquina_cafe.domain.stock import ItemEstoque

PORCAO_ACUCAR_G = 5
MAX_PORCOES_ACUCAR = 3


@dataclass(frozen=True)
class Receita:
    """Uma unidade da bebida. ``ingredientes`` não inclui açúcar nem copo."""

    id: int
    nome: str
    ingredientes: Mapping[ItemEstoque, int]
    tempo_preparo_s: int
    preco_pdf_centavos: int


def _receita(id_: int, nome: str, quantidades: tuple[int, int, int, int], tempo_s: int, preco: int):
    itens = (ItemEstoque.AGUA, ItemEstoque.CAFE, ItemEstoque.LEITE, ItemEstoque.CHOCOLATE)
    ingredientes = {item: q for item, q in zip(itens, quantidades, strict=True) if q > 0}
    return Receita(id_, nome, MappingProxyType(ingredientes), tempo_s, preco)


CARDAPIO: tuple[Receita, ...] = (
    # id, nome, (água ml, café g, leite ml, chocolate g), preparo s, preço em centavos
    _receita(1, "Café expresso", (40, 8, 0, 0), 5, 400),
    _receita(2, "Café longo", (120, 8, 0, 0), 8, 450),
    _receita(3, "Café com leite", (40, 8, 150, 0), 10, 600),
    _receita(4, "Cappuccino", (40, 8, 100, 5), 12, 650),
    _receita(5, "Chocolate quente", (50, 0, 120, 30), 12, 700),
)
"""As cinco bebidas, com ids 1 a 5 na ordem da tabela do PDF."""

_POR_ID = {receita.id: receita for receita in CARDAPIO}


def obter_receita(produto_id: int) -> Receita:
    """Receita da bebida; ``ProdutoNaoEncontradoError`` se o id não existir."""
    try:
        return _POR_ID[produto_id]
    except KeyError:
        raise ProdutoNaoEncontradoError() from None


def consumo(receita: Receita, porcoes_acucar: int) -> dict[ItemEstoque, int]:
    """O que um pedido tira do estoque: receita + açúcar escolhido (5 g por porção) + 1 copo.

    ``porcoes_acucar`` fora de 0 a 3 é erro de programação (a API recusa antes com 400).
    """
    if not 0 <= porcoes_acucar <= MAX_PORCOES_ACUCAR:
        raise ValueError(f"Porções de açúcar fora de 0 a {MAX_PORCOES_ACUCAR}: {porcoes_acucar}.")
    itens = dict(receita.ingredientes)
    if porcoes_acucar:
        itens[ItemEstoque.ACUCAR] = PORCAO_ACUCAR_G * porcoes_acucar
    itens[ItemEstoque.COPOS] = 1
    return itens


def disponivel(receita: Receita, estoque: Mapping[ItemEstoque, int]) -> bool:
    """D-Q3: há estoque para uma unidade sem açúcar e 1 copo. Crédito e estado não contam."""
    return all(
        estoque.get(item, 0) >= quantidade for item, quantidade in consumo(receita, 0).items()
    )


def validar_preco(preco_centavos: int) -> int:
    """RN10: o operador só define preço maior que zero."""
    if preco_centavos <= 0:
        raise DadosInvalidosError("O preço deve ser maior que zero.")
    return preco_centavos
