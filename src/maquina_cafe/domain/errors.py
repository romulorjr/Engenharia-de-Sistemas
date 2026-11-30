"""Exceções de domínio.

Lançadas pelo domínio e pelos serviços quando uma regra RN01 a RN12 é violada.
Não conhecem HTTP: a tradução para status e código ``erro`` fica em
``maquina_cafe.api.errors`` (ADR 0003). Nomes em português com sufixo
``Error`` (Nomenclatura, 28/11 e 29/11/2026).
"""

from typing import ClassVar

from maquina_cafe.domain.money import format_brl


class DomainError(Exception):
    """Base das exceções de domínio. Cada subclasse define ``mensagem_padrao``."""

    mensagem_padrao: ClassVar[str] = "Operação não permitida."

    def __init__(self, mensagem: str | None = None) -> None:
        self.mensagem = mensagem if mensagem is not None else self.mensagem_padrao
        super().__init__(self.mensagem)


class DadosInvalidosError(DomainError):
    """Valor recusado por regra de domínio (ex.: denominação de crédito, RN01; preço, RN10)."""

    mensagem_padrao = "Dados inválidos."


class LimiteCreditoExcedidoError(DomainError):
    """A inserção levaria o crédito acima de R$ 50,00 (RN01, D-4b, D-Q7)."""

    mensagem_padrao = "O crédito não pode passar de R$ 50,00."


class SaldoInsuficienteError(DomainError):
    """O crédito não cobre o preço da bebida (RN02)."""

    mensagem_padrao = "O crédito não cobre o preço da bebida."

    def __init__(
        self, saldo_centavos: int | None = None, preco_centavos: int | None = None
    ) -> None:
        self.saldo_centavos = saldo_centavos
        self.preco_centavos = preco_centavos
        if saldo_centavos is None or preco_centavos is None:
            super().__init__()
            return
        super().__init__(
            f"Crédito de {format_brl(saldo_centavos)} "
            f"não cobre o preço de {format_brl(preco_centavos)}."
        )


class EstoqueInsuficienteError(DomainError):
    """Falta ingrediente, açúcar ou copo para preparar a bebida (RN02)."""

    mensagem_padrao = "Estoque insuficiente para preparar a bebida."


class MaquinaOcupadaError(DomainError):
    """A máquina está PREPARANDO (RN02, D-4a)."""

    mensagem_padrao = "A máquina está preparando outra bebida."


class EstadoInvalidoError(DomainError):
    """Operação do operador no estado errado da máquina (RN08, RN09, D-4f)."""

    mensagem_padrao = "Operação não permitida no estado atual da máquina."


class PedidoNaoCancelavelError(DomainError):
    """O pedido não está EM_PREPARO (RN05, D-Q8)."""

    mensagem_padrao = "Só é possível cancelar pedidos em preparo."


class CapacidadeExcedidaError(DomainError):
    """A reposição ultrapassa a capacidade do reservatório (RN09)."""

    mensagem_padrao = "A reposição ultrapassa a capacidade do reservatório."


class ProdutoNaoEncontradoError(DomainError):
    """Bebida inexistente."""

    mensagem_padrao = "Bebida não encontrada."


class PedidoNaoEncontradoError(DomainError):
    """Pedido inexistente."""

    mensagem_padrao = "Pedido não encontrado."


class MaquinaEmManutencaoError(DomainError):
    """A máquina está em MANUTENCAO (D-4a)."""

    mensagem_padrao = "A máquina está em manutenção."


class LimpezaPendenteError(DomainError):
    """A máquina está AGUARDANDO_LIMPEZA (RN07, D-4a)."""

    mensagem_padrao = "A máquina aguarda limpeza."
