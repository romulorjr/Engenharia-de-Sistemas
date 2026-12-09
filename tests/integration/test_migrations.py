"""ENG-PERSIST (#4): migrações Alembic, carga inicial e CLI."""

import sqlite3
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory

from maquina_cafe.config import DATABASE_URL_ENV, DEFAULT_DATABASE_URL, InvalidSettingsError
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.stock import CAPACIDADES
from maquina_cafe.persistence.database import create_engine_from, database_url_from_env
from maquina_cafe.persistence.initialization import alembic_config

ALEMBIC_INI = Path(__file__).resolve().parents[2] / "alembic.ini"


def tables(path: Path) -> set[str]:
    with sqlite3.connect(path) as connection:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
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
    full = {"alembic_version", "maquina", "reservatorio", "preco", "pedido"}
    assert found == [full, {"alembic_version"}, full]


def test_alembic_cli_uses_settings(tmp_path, monkeypatch):
    """Sem conexão compartilhada, ``alembic.ini`` usa o banco de ``MAQUINA_CAFE_DATABASE_URL``."""
    path = tmp_path / "cli.db"
    monkeypatch.setenv(DATABASE_URL_ENV, f"sqlite:///{path}")
    command.upgrade(Config(str(ALEMBIC_INI)), "head")
    assert tables(path) == {"alembic_version", "maquina", "reservatorio", "preco", "pedido"}


def test_alembic_offline_mode_is_rejected():
    """``alembic upgrade --sql`` falha em vez de aplicar no banco sem avisar."""
    with pytest.raises(RuntimeError, match="offline"):
        command.upgrade(alembic_config(), "head", sql=True)


@pytest.mark.parametrize(
    ("environ", "expected"),
    [({}, DEFAULT_DATABASE_URL), ({DATABASE_URL_ENV: "sqlite:///x.db"}, "sqlite:///x.db")],
)
def test_database_url_from_env(environ, expected):
    """A CLI lê só a URL do banco, com o mesmo padrão de ``Settings``."""
    assert database_url_from_env(environ) == expected


@pytest.mark.parametrize("valor", ["", "  "])
def test_database_url_from_env_rejects_empty(valor):
    with pytest.raises(InvalidSettingsError, match=DATABASE_URL_ENV):
        database_url_from_env({DATABASE_URL_ENV: valor})
