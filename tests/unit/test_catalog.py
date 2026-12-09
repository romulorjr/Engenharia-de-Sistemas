"""CAT01, RN10 (D-Q3) (#5): receitas do PDF, consumo e disponibilidade."""

import pytest

from maquina_cafe.domain.catalog import (
    CARDAPIO,
    MAX_PORCOES_ACUCAR,
    PORCAO_ACUCAR_G,
    consumo,
    disponivel,
    obter_receita,
    validar_preco,
)
from maquina_cafe.domain.errors import DadosInvalidosError, ProdutoNaoEncontradoError
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque

A, C, L, CH = ItemEstoque.AGUA, ItemEstoque.CAFE, ItemEstoque.LEITE, ItemEstoque.CHOCOLATE
CHEIO = dict(CAPACIDADES)


def test_menu_recipes_match_pdf():
    """Cinco receitas, ids 1 a 5, nomes, ingredientes, tempos e preços da tabela do PDF."""
    tabela = [
        (r.id, r.nome, dict(r.ingredientes), r.tempo_preparo_s, r.preco_pdf_centavos)
        for r in CARDAPIO
    ]
    assert tabela == [
        (1, "Café expresso", {A: 40, C: 8}, 5, 400),
        (2, "Café longo", {A: 120, C: 8}, 8, 450),
        (3, "Café com leite", {A: 40, C: 8, L: 150}, 10, 600),
        (4, "Cappuccino", {A: 40, C: 8, L: 100, CH: 5}, 12, 650),
        (5, "Chocolate quente", {A: 50, L: 120, CH: 30}, 12, 700),
    ]
    assert (PORCAO_ACUCAR_G, MAX_PORCOES_ACUCAR) == (5, 3)


def test_consumption_includes_sugar_and_cup():
    """Exemplo do PDF: cappuccino com 2 porções tira 40/8/100/5, 10 g de açúcar e 1 copo."""
    assert consumo(obter_receita(4), 2) == {
        A: 40,
        C: 8,
        L: 100,
        CH: 5,
        ItemEstoque.ACUCAR: 10,
        ItemEstoque.COPOS: 1,
    }
    assert consumo(obter_receita(1), 0) == {A: 40, C: 8, ItemEstoque.COPOS: 1}


@pytest.mark.parametrize("porcoes", [-1, 4])
def test_consumption_rejects_sugar_outside_0_to_3(porcoes):
    with pytest.raises(ValueError, match="açúcar"):
        consumo(obter_receita(1), porcoes)


@pytest.mark.parametrize("produto_id", [0, 6, -1])
def test_get_recipe_unknown_id_raises(produto_id):
    with pytest.raises(ProdutoNaoEncontradoError):
        obter_receita(produto_id)


@pytest.mark.parametrize("receita", CARDAPIO, ids=lambda r: r.nome)
def test_availability_ingredient_boundaries(receita):
    """Para cada ingrediente: quantidade exata → disponível; uma unidade a menos → indisponível."""
    for item, quantidade in receita.ingredientes.items():
        assert disponivel(receita, {**CHEIO, item: quantidade}), item
        assert not disponivel(receita, {**CHEIO, item: quantidade - 1}), item


def test_availability_zero_cups_makes_all_unavailable():
    assert not any(disponivel(r, {**CHEIO, ItemEstoque.COPOS: 0}) for r in CARDAPIO)
    assert all(disponivel(r, {**CHEIO, ItemEstoque.COPOS: 1}) for r in CARDAPIO)


def test_availability_ignores_sugar_stock():
    """Nenhuma receita tem açúcar; o açúcar escolhido é verificado no pedido (RN02)."""
    assert all(disponivel(r, {**CHEIO, ItemEstoque.ACUCAR: 0}) for r in CARDAPIO)


def test_validar_preco():
    """RN10: preço maior que zero."""
    assert (validar_preco(1), validar_preco(650)) == (1, 650)
    with pytest.raises(DadosInvalidosError, match="maior que zero"):
        validar_preco(0)
