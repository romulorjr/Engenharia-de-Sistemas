"""EST01 (#6): limiares de alerta de nível baixo."""

import pytest

from maquina_cafe.domain.stock import LIMIARES_ALERTA, ItemEstoque, nivel_baixo


def test_alert_thresholds_match_pdf():
    assert {item.value: limiar for item, limiar in LIMIARES_ALERTA.items()} == {
        "agua": 400,
        "cafe": 100,
        "leite": 200,
        "chocolate": 80,
        "acucar": 60,
        "copos": 10,
    }


@pytest.mark.parametrize("item", list(ItemEstoque))
def test_stock_alert_boundaries(item):
    """Estritamente abaixo: no limiar, não; um abaixo e zero, sim."""
    limiar = LIMIARES_ALERTA[item]
    assert not nivel_baixo(item, limiar)
    assert nivel_baixo(item, limiar - 1)
    assert nivel_baixo(item, 0)
