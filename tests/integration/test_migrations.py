"""ENG-PERSIST (#4): migração inicial, carga e reversão."""

import sqlite3
from pathlib import Path

import pytest
from alembic import command
from alembic.script import ScriptDirectory

from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.stock import CAPACIDADES
from maquina_cafe.persistence.database import create_engine_from
from maquina_cafe.persistence.initialization import alembic_config


def tables(path: Path) -> set[str]:
    with sqlite3.connect(path) as connection:
        rows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        return {name for (name,) in rows}


def test_migration_seed_matches_domain_capacities():
    """A carga escrita na migração 0001 é igual a ``CAPACIDADES`` e aos estados do domínio."""
    migration = ScriptDirectory.from_config(alembic_config()).get_revision("0001").module
    carga, estados = migration.CARGA, migration.ESTADOS
    assert carga == {item.value: quantidade for item, quantidade in CAPACIDADES.items()}
    assert estados == tuple(estado.value for estado in EstadoMaquina)


def test_migrations_downgrade_and_upgrade(tmp_path):
    """upgrade head → downgrade base → upgrade head funciona e deixa as duas tabelas."""
    path = tmp_path / "migracoes.db"
    engine = create_engine_from(f"sqlite:///{path}")
    config = alembic_config()
    steps = [(command.upgrade, "head"), (command.downgrade, "base"), (command.upgrade, "head")]
    found = []
    try:
        for step, revision in steps:
            with engine.begin() as connection:
                config.attributes["connection"] = connection
                step(config, revision)
            found.append(tables(path))
    finally:
        engine.dispose()
    full = {"alembic_version", "maquina", "reservatorio"}
    assert found == [full, {"alembic_version"}, full]


@pytest.mark.parametrize("sql", [False, True])
def test_migrations_require_shared_connection(sql):
    """Sem a conexão de ``initialize_database`` (ou com ``--sql``), o env.py recusa rodar."""
    with pytest.raises(RuntimeError, match="initialize_database"):
        command.upgrade(alembic_config(), "head", sql=sql)
