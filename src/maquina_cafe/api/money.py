"""Dinheiro na fronteira da API: reais no JSON, centavos na aplicação.

- ``ReaisEntrada``: campo de requisição. Aceita número JSON finito, não
  negativo, com até duas casas e abaixo de R$ 1 trilhão; entrega centavos
  (``int``). Recusas viram 400 ``DADOS_INVALIDOS`` com o ``motivo`` (ADR 0005).
- ``ReaisSaida``: campo de resposta. Recebe centavos (``int`` estrito) e é
  escrito no JSON como número em reais com duas casas (ADR 0007).

São dois tipos porque um só confundiria centavos com reais: um modelo de
resposta construído com ``450`` centavos passaria pelo validador de entrada e
viraria R$ 450,00.

Limitação conhecida (ADR 0007): o parser JSON converte números em ``float``
antes da validação, então literais com mais de 15 algarismos significativos
chegam arredondados (``4.999999999999999999`` chega como ``5.0``).
"""

import math
from decimal import Decimal
from typing import Annotated, Any

from pydantic import BeforeValidator, PlainSerializer, Strict, WithJsonSchema
from pydantic_core import PydanticCustomError

from maquina_cafe.api.errors import Motivo

LIMITE_CENTAVOS = 10**14
"""Primeiro valor recusado (R$ 1 trilhão). Até ele, ``f"{c / 100:.2f}"`` é exato."""

_SCHEMA: dict[str, Any] = {
    "type": "number",
    "multipleOf": 0.01,
    "minimum": 0,
    "description": "Valor em reais com duas casas decimais (ADRs 0005 e 0007).",
    "examples": [4.5],
}


def _recusar(motivo: Motivo, mensagem: str) -> PydanticCustomError:
    return PydanticCustomError(motivo.value, mensagem)


def cents_from_reais(value: Any) -> int:
    """Converte reais (número JSON) em centavos ou recusa o valor."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise _recusar(Motivo.TIPO_INVALIDO, "Valor monetário deve ser um número.")
    if isinstance(value, float) and not math.isfinite(value):
        raise _recusar(Motivo.VALOR_NAO_FINITO, "Valor monetário deve ser finito.")
    reais = Decimal(str(value))
    if reais < 0:
        raise _recusar(Motivo.ABAIXO_DO_MINIMO, "Valor monetário não pode ser negativo.")
    if reais.as_tuple().exponent < -2:  # type: ignore[operator]  # finito: expoente é int
        raise _recusar(Motivo.CASAS_DECIMAIS, "Valor monetário com mais de duas casas.")
    centavos = int(reais * 100)
    if centavos >= LIMITE_CENTAVOS:
        raise _recusar(Motivo.ACIMA_DO_MAXIMO, "Valor monetário acima do máximo.")
    return centavos


def reais_from_cents(centavos: int) -> float:
    """Converte centavos em reais para o JSON; recusa valores fora da faixa exata."""
    if not 0 <= centavos < LIMITE_CENTAVOS:
        raise ValueError(f"Centavos fora da faixa da API: {centavos}.")
    return centavos / 100


ReaisEntrada = Annotated[int, BeforeValidator(cents_from_reais), WithJsonSchema(_SCHEMA)]
ReaisSaida = Annotated[
    int,
    Strict(),
    PlainSerializer(reais_from_cents, return_type=float, when_used="json"),
    WithJsonSchema(_SCHEMA),
]
