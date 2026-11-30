"""Banco da aplicação em execução (#4): engine, inicialização e unidades de trabalho.

``create_app`` usa esta classe para não importar SQLAlchemy na camada ``api``
(regra de camadas, ``tests/unit/test_architecture.py``).
"""

from maquina_cafe.persistence.database import create_engine_from
from maquina_cafe.persistence.initialization import initialize_database
from maquina_cafe.persistence.unit_of_work import SqlAlchemyUnitOfWork


class Database:
    """Criar não abre o banco; ``initialize`` abre e aplica as migrações."""

    def __init__(self, database_url: str) -> None:
        self._engine = create_engine_from(database_url)

    def initialize(self) -> None:
        initialize_database(self._engine)

    def unit_of_work(self) -> SqlAlchemyUnitOfWork:
        """Fábrica de unidades de trabalho (``UnitOfWorkFactory``, contrato C-03)."""
        return SqlAlchemyUnitOfWork(self._engine)

    def dispose(self) -> None:
        self._engine.dispose()
