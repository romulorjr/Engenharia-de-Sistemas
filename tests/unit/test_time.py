"""Contrato C-12: instantes da API no horário de Brasília, com deslocamento."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from maquina_cafe.api.time import format_instant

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
