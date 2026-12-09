"""Unidade de trabalho SQLAlchemy (#4, ADR 0002, contrato C-03).

Cada bloco ``with`` é uma transação. A primeira instrução abre ``BEGIN IMMEDIATE``
(``persistence/database.py``), então até uma leitura reserva o banco e duas
operações concorrentes se serializam.
"""

from typing import Self

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from maquina_cafe.persistence.orders import SqlAlchemyPedidoRepository
from maquina_cafe.persistence.prices import SqlAlchemyPrecoRepository
from maquina_cafe.persistence.repositories import (
    SqlAlchemyEstoqueRepository,
    SqlAlchemyMaquinaRepository,
)


class SqlAlchemyUnitOfWork:
    """Uma sessão por bloco; commit no fim, rollback com exceção."""

    maquina: SqlAlchemyMaquinaRepository
    estoque: SqlAlchemyEstoqueRepository
    precos: SqlAlchemyPrecoRepository
    pedidos: SqlAlchemyPedidoRepository

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._session: Session | None = None

    def __enter__(self) -> Self:
        if self._session is not None:
            raise RuntimeError("Unidade de trabalho já está aberta.")
        session = Session(self._engine, expire_on_commit=False)
        self._session = session
        self.maquina = SqlAlchemyMaquinaRepository(session)
        self.estoque = SqlAlchemyEstoqueRepository(session)
        self.precos = SqlAlchemyPrecoRepository(session)
        self.pedidos = SqlAlchemyPedidoRepository(session)
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        session, self._session = self._session, None
        try:
            if exc_type is None:
                session.commit()
            else:
                session.rollback()
        finally:
            session.close()
