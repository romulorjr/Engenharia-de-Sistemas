"""Modelos ORM do esquema (#4). Espelham as migrações, que são escritas à mão.

As restrições só garantem integridade (valores impossíveis). Limites de negócio,
como o crédito máximo (RN01) e a capacidade de cada reservatório (RN09), ficam
no domínio.
"""

from collections.abc import Iterable
from enum import StrEnum

from sqlalchemy import CheckConstraint, Integer, MetaData, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.stock import ItemEstoque


def valores_permitidos(coluna: str, valores: Iterable[StrEnum]) -> str:
    """Expressão SQL ``coluna IN ('a', 'b')`` para um ``CHECK``."""
    return f"{coluna} IN ({', '.join(f"'{valor}'" for valor in valores)})"


class Base(DeclarativeBase):
    """Base declarativa; ``Base.metadata`` é o alvo das migrações."""

    metadata = MetaData(naming_convention={"ck": "ck_%(table_name)s_%(constraint_name)s"})


class MaquinaModel(Base):
    """Linha única (``id = 1``) com o estado da máquina."""

    __tablename__ = "maquina"
    __table_args__ = (
        CheckConstraint("id = 1", name="unica"),
        CheckConstraint(valores_permitidos("estado", EstadoMaquina), name="estado"),
        CheckConstraint("credito_centavos >= 0", name="credito"),
        CheckConstraint("preparos_desde_limpeza >= 0", name="preparos"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    estado: Mapped[str] = mapped_column(Text)
    credito_centavos: Mapped[int] = mapped_column(Integer)
    preparos_desde_limpeza: Mapped[int] = mapped_column(Integer)


class ReservatorioModel(Base):
    """Quantidade atual de um item do estoque (ml, g ou unidades)."""

    __tablename__ = "reservatorio"
    __table_args__ = (
        CheckConstraint(valores_permitidos("item", ItemEstoque), name="item"),
        CheckConstraint("quantidade >= 0", name="quantidade"),
    )

    item: Mapped[str] = mapped_column(Text, primary_key=True)
    quantidade: Mapped[int] = mapped_column(Integer)


class PrecoModel(Base):
    """Preço vigente de uma bebida, em centavos (#5, RN10). Migração ``0002``."""

    __tablename__ = "preco"
    __table_args__ = (
        CheckConstraint("produto_id BETWEEN 1 AND 5", name="produto"),
        CheckConstraint("preco_centavos > 0", name="positivo"),
    )

    produto_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    preco_centavos: Mapped[int] = mapped_column(Integer)
