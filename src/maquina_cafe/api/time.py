"""Instantes na API: sempre escritos no horário de Brasília, com o deslocamento.

O fuso America/Sao_Paulo não tem horário de verão desde 2019; o deslocamento
fixo UTC-03:00 dispensa o pacote ``tzdata`` (D-Q6). Precisão de segundos, como
no exemplo do PDF (``"previsaoTermino": "2026-03-10T14:30:12"``), com o
deslocamento explícito.
"""

from datetime import datetime, timedelta, timezone

API_TIMEZONE = timezone(timedelta(hours=-3), "America/Sao_Paulo")


def format_instant(instante: datetime) -> str:
    """Formata ``instante`` (com fuso) como ``2026-11-30T14:30:12-03:00``."""
    if instante.tzinfo is None:
        raise ValueError("Instantes da API precisam ter fuso.")
    return instante.astimezone(API_TIMEZONE).replace(microsecond=0).isoformat()
