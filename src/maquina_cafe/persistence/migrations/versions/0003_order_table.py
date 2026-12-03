"""Tabela de pedidos (#9, RN02 a RN05, ADR 0002).

Instantes em UTC sem fuso (o repository converte). O índice único parcial
``ux_pedido_um_em_preparo`` impede dois pedidos EM_PREPARO; é a segunda barreira,
depois do ``BEGIN IMMEDIATE``.

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

STATUS = ("EM_PREPARO", "CONCLUIDO", "CANCELADO")


def upgrade() -> None:
    em = ", ".join(f"'{status}'" for status in STATUS)
    op.create_table(
        "pedido",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("produto_id", sa.Integer, nullable=False),
        sa.Column("acucar", sa.Integer, nullable=False),
        sa.Column("preco_centavos", sa.Integer, nullable=False),
        sa.Column("status", sa.Text, nullable=False),
        sa.Column("criado_em", sa.DateTime, nullable=False),
        sa.Column("previsao_termino", sa.DateTime, nullable=False),
        sa.Column("concluido_em", sa.DateTime, nullable=True),
        sa.Column("cancelado_em", sa.DateTime, nullable=True),
        sa.ForeignKeyConstraint(["produto_id"], ["preco.produto_id"], name="fk_pedido_produto"),
        sa.CheckConstraint("acucar BETWEEN 0 AND 3", name="ck_pedido_acucar"),
        sa.CheckConstraint("preco_centavos > 0", name="ck_pedido_preco"),
        sa.CheckConstraint(f"status IN ({em})", name="ck_pedido_status"),
        sa.CheckConstraint(
            "(status = 'CONCLUIDO') = (concluido_em IS NOT NULL)", name="ck_pedido_concluido_em"
        ),
        sa.CheckConstraint(
            "(status = 'CANCELADO') = (cancelado_em IS NOT NULL)", name="ck_pedido_cancelado_em"
        ),
        sqlite_autoincrement=True,
    )
    op.create_index(
        "ux_pedido_um_em_preparo",
        "pedido",
        ["status"],
        unique=True,
        sqlite_where=sa.text("status = 'EM_PREPARO'"),
    )


def downgrade() -> None:
    op.drop_index("ux_pedido_um_em_preparo", table_name="pedido")
    op.drop_table("pedido")
