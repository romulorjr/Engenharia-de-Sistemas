"""Fixtures comuns a todos os testes.

Este arquivo não importa FastAPI, para que os testes unitários rodem sem a
camada HTTP. Fixtures que dependem de FastAPI ficam em
``tests/integration/conftest.py``.
"""

from datetime import UTC, datetime, timedelta

import pytest

from maquina_cafe.config import Settings

OPERADOR = "operador"
SENHA = "senha-de-teste"
SEGREDO = "segredo-de-teste-com-64-bytes-para-o-hs512-tambem-nao-gerar-aviso"
INICIO = datetime(2026, 11, 30, 17, 0, tzinfo=UTC)  # 14:00 em Brasília


class FakeClock:
    """Relógio falso (ADR 0006): só avança quando o teste manda."""

    def __init__(self, inicio: datetime = INICIO) -> None:
        self._agora = inicio

    def now(self) -> datetime:
        return self._agora

    def advance(self, seconds: float) -> None:
        self._agora += timedelta(seconds=seconds)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def settings(tmp_path) -> Settings:
    """Configuração de teste com banco em arquivo temporário (ADR 0006)."""
    return Settings(
        operador_usuario=OPERADOR,
        operador_senha=SENHA,
        jwt_secret=SEGREDO,
        database_url=f"sqlite:///{tmp_path / 'maquina_cafe_test.db'}",
    )


@pytest.fixture
def operator_env(monkeypatch) -> None:
    """Variáveis obrigatórias do operador no ambiente do processo."""
    monkeypatch.setenv("OPERADOR_USUARIO", OPERADOR)
    monkeypatch.setenv("OPERADOR_SENHA", SENHA)
    monkeypatch.setenv("JWT_SECRET", SEGREDO)
