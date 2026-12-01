"""Base dos modelos de requisição e resposta da API (contrato C-04).

Atributos em ``snake_case`` no Python e em ``camelCase`` no JSON, como nos
exemplos do PDF (``produtoId``, ``creditoRestante``, ``previsaoTermino``).
"""

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
