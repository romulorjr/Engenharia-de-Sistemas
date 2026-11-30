"""Esquema inicial: máquina e seis reservatórios, com a carga do EST01 (#4).

Os valores ficam escritos aqui, e não importados do domínio: a migração é o
retrato deste momento. Mudança de capacidade vira outra migração.
``test_migration_seed_matches_domain_capacities`` falha se a carga e
``domain.stock.CAPACIDADES`` divergirem.

Revision ID: 0001
Revises:
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ESTADOS = ("PRONTA", "PREPARANDO", "AGUARDANDO_LIMPEZA", "MANUTENCAO")
CARGA = {"agua": 2000, "cafe": 500, "leite": 1000, "chocolate": 400, "acucar": 300, "copos": 50}


def _em(coluna: str, valores: Sequence[str]) -> str:
    return f"{coluna} IN ({', '.join(f"'{valor}'" for valor in valores)})"


def upgrade() -> None:
    maquina = op.create_table(
        "maquina",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("estado", sa.Text, nullable=False),
        sa.Column("credito_centavos", sa.Integer, nullable=False),
        sa.Column("preparos_desde_limpeza", sa.Integer, nullable=False),
        sa.CheckConstraint("id = 1", name="ck_maquina_unica"),
        sa.CheckConstraint(_em("estado", ESTADOS), name="ck_maquina_estado"),
        sa.CheckConstraint("credito_centavos >= 0", name="ck_maquina_credito"),
        sa.CheckConstraint("preparos_desde_limpeza >= 0", name="ck_maquina_preparos"),
    )
    reservatorio = op.create_table(
        "reservatorio",
        sa.Column("item", sa.Text, primary_key=True),
        sa.Column("quantidade", sa.Integer, nullable=False),
        sa.CheckConstraint(_em("item", tuple(CARGA)), name="ck_reservatorio_item"),
        sa.CheckConstraint("quantidade >= 0", name="ck_reservatorio_quantidade"),
    )
    op.bulk_insert(
        maquina, [{"id": 1, "estado": "PRONTA", "credito_centavos": 0, "preparos_desde_limpeza": 0}]
    )
    op.bulk_insert(reservatorio, [{"item": item, "quantidade": q} for item, q in CARGA.items()])


def downgrade() -> None:
    op.drop_table("reservatorio")
    op.drop_table("maquina")
