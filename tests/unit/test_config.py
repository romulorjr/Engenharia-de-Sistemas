"""ENG-INFRA (#2), RN11 (#12): configuração por variáveis de ambiente."""

import dataclasses

import pytest

from maquina_cafe.config import (
    DATABASE_URL_ENV,
    DEFAULT_DATABASE_URL,
    JWT_SECRET_ENV,
    OPERADOR_SENHA_ENV,
    OPERADOR_USUARIO_ENV,
    WEB_CONCURRENCY_ENV,
    InvalidSettingsError,
    Settings,
)

SEGREDO = "s" * 32
BASE = {OPERADOR_USUARIO_ENV: "op", OPERADOR_SENHA_ENV: "pw", JWT_SECRET_ENV: SEGREDO}


def test_settings_default_database_url():
    """Variável de banco ausente usa o SQLite padrão."""
    assert Settings.from_env(BASE).database_url == "sqlite:///maquina_cafe.db"
    assert DEFAULT_DATABASE_URL == "sqlite:///maquina_cafe.db"


def test_settings_reads_environment():
    environ = {**BASE, DATABASE_URL_ENV: "sqlite:///outro.db"}
    settings = Settings.from_env(environ)
    assert settings.database_url == "sqlite:///outro.db"
    assert (settings.operador_usuario, settings.operador_senha) == ("op", "pw")
    assert settings.jwt_secret == SEGREDO


def test_settings_reads_process_environment_by_default(monkeypatch, operator_env):
    monkeypatch.setenv(DATABASE_URL_ENV, "sqlite:///processo.db")
    assert Settings.from_env().database_url == "sqlite:///processo.db"


@pytest.mark.parametrize("nome", [DATABASE_URL_ENV, *BASE])
@pytest.mark.parametrize("valor", ["", " ", "\t\n"])
def test_settings_rejects_empty_value(nome, valor):
    """Variável definida e vazia (ou só espaços) impede a criação da configuração."""
    with pytest.raises(InvalidSettingsError, match=f"{nome} não pode ser vazia"):
        Settings.from_env({**BASE, nome: valor})


def test_settings_lists_every_missing_required_variable():
    """ADR 0004: sem credenciais e segredo a aplicação não inicia e diz o que falta."""
    with pytest.raises(InvalidSettingsError) as erro:
        Settings.from_env({})
    assert "OPERADOR_USUARIO, OPERADOR_SENHA, JWT_SECRET" in str(erro.value)


@pytest.mark.parametrize("tamanho", [1, 31])
def test_settings_rejects_short_secret(tamanho):
    with pytest.raises(InvalidSettingsError, match="32 bytes"):
        Settings.from_env({**BASE, JWT_SECRET_ENV: "x" * tamanho})


@pytest.mark.parametrize(("usuario", "senha"), [(" ", "pw"), ("op", "")])
def test_settings_rejects_empty_credentials_when_built_directly(usuario, senha):
    with pytest.raises(InvalidSettingsError, match="não podem ser vazios"):
        Settings(operador_usuario=usuario, operador_senha=senha, jwt_secret=SEGREDO)


def test_settings_accepts_secret_of_exactly_32_bytes():
    assert Settings(operador_usuario="op", operador_senha="pw", jwt_secret="é" * 16)


def test_settings_repr_hides_password_and_secret(settings):
    texto = repr(settings)
    assert settings.operador_senha not in texto
    assert settings.jwt_secret not in texto
    assert settings.operador_usuario in texto


def test_settings_is_immutable(settings):
    with pytest.raises(dataclasses.FrozenInstanceError):
        settings.database_url = "sqlite:///alterado.db"  # type: ignore[misc]


@pytest.mark.parametrize(
    ("valor", "esperado"), [("2", 2), ("1", 1), ("", None), ("abc", None), (None, None)]
)
def test_settings_reads_web_concurrency(valor, esperado):
    """ADR 0001 (adendo de 29/11): inteiro ou None; nunca impede a inicialização."""
    environ = dict(BASE) if valor is None else {**BASE, WEB_CONCURRENCY_ENV: valor}
    assert Settings.from_env(environ).web_concurrency == esperado
