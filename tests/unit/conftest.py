"""Fixtures dos testes unitários: unidade de trabalho em memória (sem banco)."""

from dataclasses import dataclass, field, replace
from typing import Self

import pytest

from maquina_cafe.domain.machine import MAQUINA_INICIAL, Maquina
from maquina_cafe.domain.order import Pedido, StatusPedido
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque


@dataclass
class _Maquinas:
    atual: Maquina = MAQUINA_INICIAL
    gravacoes: int = 0

    def get(self) -> Maquina:
        return self.atual

    def save(self, maquina: Maquina) -> None:
        self.atual = maquina
        self.gravacoes += 1


@dataclass
class _Estoque:
    itens: dict[ItemEstoque, int] = field(default_factory=lambda: dict(CAPACIDADES))

    def get_all(self) -> dict[ItemEstoque, int]:
        return dict(self.itens)

    def set(self, item: ItemEstoque, quantidade: int) -> None:
        self.itens[item] = quantidade


@dataclass
class _Pedidos:
    itens: dict[int, Pedido] = field(default_factory=dict)
    gravacoes: int = 0

    def add(self, pedido: Pedido) -> Pedido:
        gravado = replace(pedido, id=len(self.itens) + 1)
        self.itens[gravado.id] = gravado
        return gravado

    def get(self, pedido_id: int) -> Pedido | None:
        return self.itens.get(pedido_id)

    def get_em_preparo(self) -> Pedido | None:
        return next((p for p in self.itens.values() if p.status is StatusPedido.EM_PREPARO), None)

    def save(self, pedido: Pedido) -> None:
        self.itens[pedido.id] = pedido
        self.gravacoes += 1


@dataclass
class InMemoryUnitOfWork:
    """Repositories de ``services.unit_of_work`` usados pelos testes; sem transação."""

    maquina: _Maquinas = field(default_factory=_Maquinas)
    estoque: _Estoque = field(default_factory=_Estoque)
    pedidos: _Pedidos = field(default_factory=_Pedidos)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc_info: object) -> None:
        return None


@pytest.fixture
def memory_uow() -> InMemoryUnitOfWork:
    return InMemoryUnitOfWork()
