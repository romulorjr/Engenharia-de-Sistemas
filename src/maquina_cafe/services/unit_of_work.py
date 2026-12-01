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
from typing import Protocol, Self

from maquina_cafe.domain.machine import Maquina
from maquina_cafe.domain.stock import ItemEstoque


class MaquinaRepository(Protocol):
    def get(self) -> Maquina: ...
    def save(self, maquina: Maquina) -> None: ...


class EstoqueRepository(Protocol):
    def get_all(self) -> dict[ItemEstoque, int]: ...
    def set(self, item: ItemEstoque, quantidade: int) -> None: ...


class UnitOfWork(Protocol):
    maquina: MaquinaRepository
    estoque: EstoqueRepository

    def __enter__(self) -> Self: ...

    # Commit sem exceção, rollback com exceção; nunca engole a exceção.
    def __exit__(self, *exc_info: object) -> None: ...


UnitOfWorkFactory = Callable[[], UnitOfWork]
