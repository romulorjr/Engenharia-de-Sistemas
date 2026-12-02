"""Repositories SQLAlchemy da máquina e do estoque (#4, contrato C-03).

Recebem a sessão da unidade de trabalho, traduzem linhas em objetos do domínio e
nunca fazem commit.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from maquina_cafe.domain.machine import EstadoMaquina, Maquina
from maquina_cafe.domain.stock import ItemEstoque
from maquina_cafe.persistence.models import MaquinaModel, ReservatorioModel

MAQUINA_ID = 1


class MissingSeedError(RuntimeError):
    """Linha criada pela migração 0001 não existe: o banco não foi inicializado."""


class SqlAlchemyMaquinaRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self) -> Maquina:
        linha = self._linha()
        return Maquina(
            EstadoMaquina(linha.estado), linha.credito_centavos, linha.preparos_desde_limpeza
        )

    def save(self, maquina: Maquina) -> None:
        linha = self._linha()
        linha.estado = maquina.estado.value
        linha.credito_centavos = maquina.credito_centavos
        linha.preparos_desde_limpeza = maquina.preparos_desde_limpeza

    def _linha(self) -> MaquinaModel:
        linha = self._session.get(MaquinaModel, MAQUINA_ID)
        if linha is None:
            raise MissingSeedError("Tabela maquina sem a linha 1; aplique as migrações.")
        return linha


class SqlAlchemyEstoqueRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_all(self) -> dict[ItemEstoque, int]:
        """Quantidades na ordem de ``ItemEstoque`` (a mesma do EST01)."""
        linhas = self._session.scalars(select(ReservatorioModel))
        por_item = {linha.item: linha.quantidade for linha in linhas}
        faltando = [item.value for item in ItemEstoque if item.value not in por_item]
        if faltando:
            raise MissingSeedError(f"Reservatórios ausentes: {', '.join(faltando)}.")
        return {item: por_item[item.value] for item in ItemEstoque}

    def set(self, item: ItemEstoque, quantidade: int) -> None:
        linha = self._session.get(ReservatorioModel, item.value)
        if linha is None:
            raise MissingSeedError(f"Reservatório ausente: {item.value}.")
        linha.quantidade = quantidade
