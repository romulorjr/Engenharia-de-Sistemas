"""Ajustes do OpenAPI ao contrato de erros (ADR 0003, spec da #18).

O FastAPI documenta, em toda rota com parâmetros ou corpo, uma resposta 422 com
o schema ``HTTPValidationError``. A API responde 400 com o envelope ``Erro``.
Este módulo troca uma coisa pela outra e mantém os 422 declarados pelas
próprias rotas (ex.: ``CAPACIDADE_EXCEDIDA``).
"""

import copy
import json
from typing import Any

from fastapi import FastAPI

from maquina_cafe.api.errors import Erro

REF_PREFIX = "#/components/schemas/"
DEFAULT_VALIDATION_SCHEMAS = ("HTTPValidationError", "ValidationError")
RESPOSTA_400: dict[str, Any] = {
    "description": "Dados inválidos",
    "content": {
        "application/json": {
            "schema": {"$ref": f"{REF_PREFIX}Erro"},
            "example": {
                "erro": "DADOS_INVALIDOS",
                "mensagem": "Dados inválidos: 'acucar' está acima do máximo permitido.",
                "detalhes": [{"campo": "acucar", "motivo": "ACIMA_DO_MAXIMO"}],
            },
        }
    },
}


def _is_default_validation_response(response: dict[str, Any]) -> bool:
    return "HTTPValidationError" in json.dumps(response)


def _adjust_operation(operation: dict[str, Any]) -> None:
    responses = operation.setdefault("responses", {})
    resposta_422 = responses.get("422")
    if resposta_422 is not None and _is_default_validation_response(resposta_422):
        del responses["422"]
    recebe_dados = "parameters" in operation or "requestBody" in operation
    if recebe_dados and "400" not in responses:
        responses["400"] = copy.deepcopy(RESPOSTA_400)


def _ensure_error_schemas(schemas: dict[str, Any]) -> None:
    gerado = Erro.model_json_schema(ref_template=REF_PREFIX + "{model}")
    for nome, definicao in gerado.pop("$defs", {}).items():
        schemas.setdefault(nome, definicao)
    schemas.setdefault("Erro", gerado)


def _drop_unused_validation_schemas(schema: dict[str, Any]) -> None:
    """Remove ``HTTPValidationError`` e depois ``ValidationError`` se ninguém os usa."""
    schemas = schema["components"]["schemas"]
    for nome in DEFAULT_VALIDATION_SCHEMAS:
        definicao = schemas.pop(nome, None)
        if definicao is not None and f"{REF_PREFIX}{nome}" in json.dumps(schema):
            schemas[nome] = definicao


def adjust_error_responses(schema: dict[str, Any]) -> dict[str, Any]:
    """Aplica o contrato de erros ao OpenAPI gerado. Pode ser chamada mais de uma vez."""
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            if isinstance(operation, dict) and "responses" in operation:
                _adjust_operation(operation)
    schemas = schema.setdefault("components", {}).setdefault("schemas", {})
    _ensure_error_schemas(schemas)
    _drop_unused_validation_schemas(schema)
    return schema


def install_openapi(app: FastAPI) -> None:
    """Faz ``app.openapi()`` (e ``/openapi.json``) devolver o esquema ajustado."""

    def openapi() -> dict[str, Any]:
        return adjust_error_responses(FastAPI.openapi(app))

    app.openapi = openapi  # type: ignore[method-assign]
