"""Modelos ORM do esquema (#4). Espelham as migrações, que são escritas à mão.

As restrições só garantem integridade (valores impossíveis). Limites de negócio,
como o crédito máximo (RN01) e a capacidade de cada reservatório (RN09), ficam
no domínio.
"""

from collections.abc import Iterable
from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, MetaData, Text, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.order import StatusPedido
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


class PedidoModel(Base):
    """Pedido (#9). Instantes em UTC sem fuso; ``persistence/orders.py`` converte."""

    __tablename__ = "pedido"
    __table_args__ = (
        CheckConstraint("acucar BETWEEN 0 AND 3", name="acucar"),
        CheckConstraint("preco_centavos > 0", name="preco"),
        CheckConstraint(valores_permitidos("status", StatusPedido), name="status"),
        CheckConstraint("(status = 'CONCLUIDO') = (concluido_em IS NOT NULL)", name="concluido_em"),
        CheckConstraint("(status = 'CANCELADO') = (cancelado_em IS NOT NULL)", name="cancelado_em"),
        Index(
            "ux_pedido_um_em_preparo",
            "status",
            unique=True,
            sqlite_where=text("status = 'EM_PREPARO'"),
        ),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    produto_id: Mapped[int] = mapped_column(Integer, ForeignKey("preco.produto_id"))
    acucar: Mapped[int] = mapped_column(Integer)
    preco_centavos: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(DateTime)
    previsao_termino: Mapped[datetime] = mapped_column(DateTime)
    concluido_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cancelado_em: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
