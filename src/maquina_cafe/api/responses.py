"""Resposta JSON com dinheiro escrito com duas casas decimais (ADR 0007).

Na API, ``float`` só representa dinheiro: o tipo ``ReaisSaida`` serializa
centavos como ``float`` em reais, e esta classe escreve todo ``float`` com
exatamente duas casas (``4.50``, ``0.00``). O restante segue a
``JSONResponse`` do Starlette: UTF-8, sem escapar acentos, separadores
compactos e sem ``NaN``.
"""

import json
import math
from typing import Any

from starlette.responses import JSONResponse


def _key(chave: Any) -> str:
    return json.dumps(str(chave), ensure_ascii=False)


def encode_json(value: Any) -> str:
    """Codifica ``value`` em JSON, escrevendo ``float`` com duas casas decimais."""
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Valores não finitos não são aceitos no JSON da API.")
        return f"{value:.2f}"
    if isinstance(value, dict):
        itens = (f"{_key(chave)}:{encode_json(item)}" for chave, item in value.items())
        return "{" + ",".join(itens) + "}"
    if isinstance(value, list | tuple):
        return "[" + ",".join(encode_json(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


class MoneyJSONResponse(JSONResponse):
    """Resposta padrão da aplicação (``FastAPI(default_response_class=...)``)."""

    def render(self, content: Any) -> bytes:
        return encode_json(content).encode("utf-8")
