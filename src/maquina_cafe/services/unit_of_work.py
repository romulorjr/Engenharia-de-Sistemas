"""Interfaces da unidade de trabalho e dos repositories (ADR 0002, contrato C-03).

Os serviços dependem só destas interfaces, sem SQLAlchemy. A implementação fica em
``persistence/unit_of_work.py``. Uso:

    with uow_factory() as uow:
        maquina = uow.maquina.get()
        uow.maquina.save(replace(maquina, credito_centavos=...))

Sem exceção, tudo é gravado no fim do bloco; com exceção, nada é gravado e a
exceção continua. Repositories nunca fazem commit.
"""

from collections.abc import Callable
from datetime import datetime
from typing import Protocol, Self

from maquina_cafe.domain.machine import Maquina
from maquina_cafe.domain.order import Pedido
from maquina_cafe.domain.stock import ItemEstoque


class MaquinaRepository(Protocol):
    def get(self) -> Maquina: ...
    def save(self, maquina: Maquina) -> None: ...


class EstoqueRepository(Protocol):
    def get_all(self) -> dict[ItemEstoque, int]: ...
    def set(self, item: ItemEstoque, quantidade: int) -> None: ...


class PrecoRepository(Protocol):
    """Preços em centavos (#5, contrato C-08); ``get`` e ``set`` lançam
    ``ProdutoNaoEncontradoError`` para bebida sem preço."""

    def get(self, produto_id: int) -> int: ...
    def get_all(self) -> dict[int, int]: ...
    def set(self, produto_id: int, preco_centavos: int) -> None: ...


class PedidoRepository(Protocol):
    """Pedidos (#9, contrato C-11). Instantes sempre com fuso (UTC)."""

    def add(self, pedido: Pedido) -> Pedido: ...  # devolve o pedido com id
    def get(self, pedido_id: int) -> Pedido | None: ...
    def get_em_preparo(self) -> Pedido | None: ...
    def save(self, pedido: Pedido) -> None: ...  # status e instantes de um pedido gravado

    # CONCLUIDO com concluido_em em [inicio, fim] (#17)
    def list_concluidos(self, inicio: datetime, fim: datetime) -> list[Pedido]: ...


class UnitOfWork(Protocol):
    maquina: MaquinaRepository
    estoque: EstoqueRepository
    precos: PrecoRepository
    pedidos: PedidoRepository

    def __enter__(self) -> Self: ...

    # Commit sem exceção, rollback com exceção; nunca engole a exceção.
    def __exit__(self, *exc_info: object) -> None: ...


UnitOfWorkFactory = Callable[[], UnitOfWork]
