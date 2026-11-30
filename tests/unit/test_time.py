"""Contrato C-12: instantes da API no horário de Brasília, com deslocamento."""

from datetime import UTC, datetime, timedelta, timezone

import pytest
from pydantic_core import PydanticCustomError

from maquina_cafe.api.time import format_instant, parse_instant

BRASILIA = timezone(timedelta(hours=-3))


@pytest.mark.parametrize(
    ("instante", "texto"),
    [
        (datetime(2026, 11, 30, 17, 30, 12, 999999, tzinfo=UTC), "2026-11-30T14:30:12-03:00"),
        (datetime(2026, 12, 1, 2, 0, tzinfo=UTC), "2026-11-30T23:00:00-03:00"),
        (
            datetime(2026, 11, 30, 14, 0, tzinfo=timezone(timedelta(hours=-3))),
            "2026-11-30T14:00:00-03:00",
        ),
    ],
)
def test_format_instant(instante, texto):
    assert format_instant(instante) == texto


def test_format_instant_rejects_naive_datetime():
    with pytest.raises(ValueError, match="fuso"):
        format_instant(datetime(2026, 11, 30, 14, 0))


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("2026-11-01T00:00:00", datetime(2026, 11, 1, 3, 0, tzinfo=UTC)),
        ("2026-11-01T03:00:00Z", datetime(2026, 11, 1, 3, 0, tzinfo=UTC)),
        ("2026-11-01T03:00:00+00:00", datetime(2026, 11, 1, 3, 0, tzinfo=UTC)),
        ("2026-11-01T00:00:00.250-03:00", datetime(2026, 11, 1, 3, 0, 0, 250000, tzinfo=UTC)),
    ],
)
def test_parse_instant_accepted_formats(texto, esperado):
    """D-Q6: sem fuso é America/Sao_Paulo (-03:00); Z e deslocamentos aceitos."""
    assert parse_instant(texto) == esperado


@pytest.mark.parametrize(
    "valor", ["2026-11-01", "30/11/2026 10:00", "2026-02-30T00:00:00", "", 20261101, None]
)
def test_parse_instant_rejects_invalid(valor):
    with pytest.raises(PydanticCustomError) as erro:
        parse_instant(valor)
    assert erro.value.type == "FORMATO_INVALIDO"
