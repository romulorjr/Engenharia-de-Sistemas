"""ENG-API (#18): exceções de domínio e formatação de valores nas mensagens."""

import pytest

from maquina_cafe.domain import errors
from maquina_cafe.domain.errors import DomainError, SaldoInsuficienteError
from maquina_cafe.domain.money import format_brl

DEFAULT_MESSAGES = {
    errors.DadosInvalidosError: "Dados inválidos.",
    errors.LimiteCreditoExcedidoError: "O crédito não pode passar de R$ 50,00.",
    errors.SaldoInsuficienteError: "O crédito não cobre o preço da bebida.",
    errors.EstoqueInsuficienteError: "Estoque insuficiente para preparar a bebida.",
    errors.MaquinaOcupadaError: "A máquina está preparando outra bebida.",
    errors.EstadoInvalidoError: "Operação não permitida no estado atual da máquina.",
    errors.PedidoNaoCancelavelError: "Só é possível cancelar pedidos em preparo.",
    errors.CapacidadeExcedidaError: "A reposição ultrapassa a capacidade do reservatório.",
    errors.ProdutoNaoEncontradoError: "Bebida não encontrada.",
    errors.PedidoNaoEncontradoError: "Pedido não encontrado.",
    errors.MaquinaEmManutencaoError: "A máquina está em manutenção.",
    errors.LimpezaPendenteError: "A máquina aguarda limpeza.",
}


def all_subclasses(cls: type) -> set[type]:
    """Subclasses definidas em ``maquina_cafe.domain.errors`` (ignora classes de teste)."""
    found = set()
    for sub in cls.__subclasses__():
        if sub.__module__ == errors.__name__:
            found.add(sub)
        found |= all_subclasses(sub)
    return found


def test_every_domain_error_has_a_tested_default_message():
    """A tabela deste teste cobre todas as subclasses de DomainError."""
    assert set(DEFAULT_MESSAGES) == all_subclasses(DomainError)


@pytest.mark.parametrize(("cls", "expected"), DEFAULT_MESSAGES.items())
def test_default_messages(cls, expected):
    """Sem argumento, a exceção usa a mensagem padrão, também no str()."""
    exc = cls()
    assert exc.mensagem == expected
    assert str(exc) == expected
    assert isinstance(exc, DomainError)


def test_custom_message_replaces_default():
    exc = errors.EstadoInvalidoError("Só é possível reabastecer em manutenção.")
    assert exc.mensagem == "Só é possível reabastecer em manutenção."


def test_saldo_insuficiente_message_matches_pdf():
    """Exemplo 6 do PDF: crédito de R$ 3,50 e chocolate quente de R$ 7,00."""
    exc = SaldoInsuficienteError(saldo_centavos=350, preco_centavos=700)
    assert exc.mensagem == "Crédito de R$ 3,50 não cobre o preço de R$ 7,00."
    assert (exc.saldo_centavos, exc.preco_centavos) == (350, 700)


def test_saldo_insuficiente_needs_both_values_for_detailed_message():
    assert SaldoInsuficienteError(saldo_centavos=350).mensagem == (
        "O crédito não cobre o preço da bebida."
    )


@pytest.mark.parametrize(
    ("centavos", "texto"),
    [
        (0, "R$ 0,00"),
        (5, "R$ 0,05"),
        (50, "R$ 0,50"),
        (350, "R$ 3,50"),
        (5000, "R$ 50,00"),
        (123456, "R$ 1.234,56"),
        (100000000, "R$ 1.000.000,00"),
        (-350, "-R$ 3,50"),
    ],
)
def test_format_brl(centavos, texto):
    assert format_brl(centavos) == texto
