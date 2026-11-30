"""Relógio injetável (ADR 0006): serviços e API leem a hora só por aqui.

Instantes são sempre ``datetime`` com fuso (UTC). Testes usam um relógio falso.
"""

from datetime import UTC, datetime
from typing import Protocol


class Clock(Protocol):
    """Fonte da hora atual."""

    def now(self) -> datetime:
        """Instante atual, com fuso."""
        ...


class SystemClock:
    """Relógio real do sistema, em UTC."""

    def now(self) -> datetime:
        return datetime.now(UTC)
