"""Tabela de preços com os valores do PDF (#5, RN10).

Os preços ficam escritos aqui (retrato deste momento); a [P16] os altera pelo
repository. ``test_price_migration_seeds_pdf_prices`` falha se a carga e
``domain.catalog.CARDAPIO`` divergirem.

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CARGA = {1: 400, 2: 450, 3: 600, 4: 650, 5: 700}


def upgrade() -> None:
    preco = op.create_table(
        "preco",
        sa.Column("produto_id", sa.Integer, primary_key=True),
        sa.Column("preco_centavos", sa.Integer, nullable=False),
        sa.CheckConstraint("produto_id BETWEEN 1 AND 5", name="ck_preco_produto"),
        sa.CheckConstraint("preco_centavos > 0", name="ck_preco_positivo"),
    )
    op.bulk_insert(preco, [{"produto_id": i, "preco_centavos": c} for i, c in CARGA.items()])


def downgrade() -> None:
    op.drop_table("preco")
