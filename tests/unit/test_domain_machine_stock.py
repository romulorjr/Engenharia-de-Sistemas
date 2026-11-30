"""EST01, ENG-PERSIST (#4): valores iniciais da máquina e do estoque."""

from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina, Maquina
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque


def test_stock_capacities_match_pdf():
    """Capacidades do EST01, com os nomes de item do exemplo 9 do PDF."""
    assert {item.value: quantidade for item, quantidade in CAPACIDADES.items()} == {
        "agua": 2000,
        "cafe": 500,
        "leite": 1000,
        "chocolate": 400,
        "acucar": 300,
        "copos": 50,
    }
    assert set(CAPACIDADES) == set(ItemEstoque)


def test_initial_machine():
    """A máquina começa PRONTA, sem crédito e sem preparos desde a limpeza."""
    inicial = MAQUINA_INICIAL
    assert inicial == Maquina(EstadoMaquina.PRONTA, 0, 0)
    assert list(EstadoMaquina) == ["PRONTA", "PREPARANDO", "AGUARDANDO_LIMPEZA", "MANUTENCAO"]
