"""Instantes na API: sempre escritos no horário de Brasília, com o deslocamento.

O fuso America/Sao_Paulo não tem horário de verão desde 2019; o deslocamento
fixo UTC-03:00 dispensa o pacote ``tzdata`` (D-Q6). Precisão de segundos, como
no exemplo do PDF (``"previsaoTermino": "2026-03-10T14:30:12"``), com o
deslocamento explícito.
"""

import re
from datetime import datetime, timedelta, timezone

from pydantic_core import PydanticCustomError

API_TIMEZONE = timezone(timedelta(hours=-3), "America/Sao_Paulo")


def format_instant(instante: datetime) -> str:
    """Formata ``instante`` (com fuso) como ``2026-11-30T14:30:12-03:00``."""
    if instante.tzinfo is None:
        raise ValueError("Instantes da API precisam ter fuso.")
    return instante.astimezone(API_TIMEZONE).replace(microsecond=0).isoformat()


_INSTANTE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?(Z|[+-]\d{2}:\d{2})?")


def parse_instant(valor: object) -> datetime:
    """D-Q6: ISO 8601 com data e hora; sem fuso, America/Sao_Paulo (-03:00); ``Z`` e
    deslocamentos aceitos. Data sem hora e qualquer outro formato: ``FORMATO_INVALIDO``."""
    if not isinstance(valor, str) or not _INSTANTE.fullmatch(valor):
        raise PydanticCustomError("FORMATO_INVALIDO", "Data e hora ISO 8601 esperadas.")
    try:
        instante = datetime.fromisoformat(valor)
    except ValueError:
        raise PydanticCustomError("FORMATO_INVALIDO", "Data ou hora inexistente.") from None
    return instante if instante.tzinfo else instante.replace(tzinfo=API_TIMEZONE)
