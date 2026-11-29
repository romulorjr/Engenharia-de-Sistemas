"""ENG-API (#18), ADRs 0003 e 0007: o OpenAPI documenta o contrato real."""

import json

import pytest
from fastapi.testclient import TestClient
from pydantic import BaseModel

from maquina_cafe.api.app import create_app
from maquina_cafe.api.errors import Motivo, error_responses
from maquina_cafe.api.money import ReaisEntrada, ReaisSaida
from maquina_cafe.api.openapi import adjust_error_responses

REF = "#/components/schemas/"


class Entrada(BaseModel):
    valor: ReaisEntrada
    quantidade: int


class Saida(BaseModel):
    preco: ReaisSaida
    quantidade: int


def numbers_without_money_format(node, path="$"):
    """Caminhos de todo schema ``type: number`` sem ``multipleOf: 0.01``."""
    found = []
    if isinstance(node, dict):
        if node.get("type") == "number" and node.get("multipleOf") != 0.01:
            found.append(path)
        for chave, valor in node.items():
            found += numbers_without_money_format(valor, f"{path}.{chave}")
    elif isinstance(node, list):
        for indice, valor in enumerate(node):
            found += numbers_without_money_format(valor, f"{path}[{indice}]")
    return found


@pytest.fixture
def schema(settings):
    app = create_app(settings)

    def pedido(entrada: Entrada) -> Saida:
        return Saida(preco=entrada.valor, quantidade=entrada.quantidade)

    def item(item_id: int) -> dict:
        return {}

    def repor(entrada: Entrada) -> dict:
        return {}

    def status() -> dict:
        return {}

    app.add_api_route(
        "/teste/pedido",
        pedido,
        methods=["POST"],
        response_model=Saida,
        responses=error_responses(
            "CREDITO_INSUFICIENTE", "MAQUINA_OCUPADA", "ESTOQUE_INSUFICIENTE"
        ),
    )
    app.add_api_route("/teste/item/{item_id}", item, methods=["GET"])
    app.add_api_route(
        "/teste/repor", repor, methods=["POST"], responses=error_responses("CAPACIDADE_EXCEDIDA")
    )
    app.add_api_route("/teste/status", status, methods=["GET"])
    with TestClient(app) as client:
        resposta = client.get("/openapi.json")
    assert resposta.status_code == 200
    return resposta.json()


def resolve(schema, node):
    while "$ref" in node:
        node = schema["components"]["schemas"][node["$ref"].removeprefix(REF)]
    return node


def test_openapi_error_contract(schema):
    texto = json.dumps(schema)
    assert "HTTPValidationError" not in texto
    assert f"{REF}ValidationError" not in texto
    for caminho in ("/teste/pedido", "/teste/item/{item_id}", "/teste/repor"):
        operacao = next(iter(schema["paths"][caminho].values()))
        assert "400" in operacao["responses"], caminho
        conteudo = operacao["responses"]["400"]["content"]["application/json"]
        assert conteudo["schema"] == {"$ref": f"{REF}Erro"}
    pedido = schema["paths"]["/teste/pedido"]["post"]["responses"]
    assert "422" not in pedido
    assert set(pedido["409"]["content"]["application/json"]["examples"]) == {
        "MAQUINA_OCUPADA",
        "ESTOQUE_INSUFICIENTE",
    }
    assert pedido["402"]["content"]["application/json"]["examples"]["CREDITO_INSUFICIENTE"][
        "value"
    ] == {
        "erro": "CREDITO_INSUFICIENTE",
        "mensagem": "Crédito de R$ 3,50 não cobre o preço de R$ 7,00.",
    }


def test_route_declared_422_is_kept(schema):
    repor = schema["paths"]["/teste/repor"]["post"]["responses"]
    exemplos = repor["422"]["content"]["application/json"]["examples"]
    assert set(exemplos) == {"CAPACIDADE_EXCEDIDA"}
    assert repor["422"]["content"]["application/json"]["schema"] == {"$ref": f"{REF}Erro"}


def test_route_without_input_has_no_400(schema):
    assert "400" not in schema["paths"]["/teste/status"]["get"]["responses"]


def test_openapi_detalhe_schema_is_structured(schema):
    detalhe = schema["components"]["schemas"]["DetalheErro"]
    assert set(detalhe["properties"]) == {"campo", "motivo"}
    assert detalhe["additionalProperties"] is False
    motivo = resolve(schema, detalhe["properties"]["motivo"])
    assert motivo["enum"] == [m.value for m in Motivo]


def test_openapi_money_fields(schema):
    schemas = schema["components"]["schemas"]
    for nome, campo in (("Entrada", "valor"), ("Saida", "preco")):
        propriedade = schemas[nome]["properties"][campo]
        assert propriedade["type"] == "number"
        assert propriedade["multipleOf"] == 0.01
        assert propriedade["minimum"] == 0


def test_openapi_numbers_are_money(schema):
    """ADR 0007: na API, ``float`` só para dinheiro."""
    assert numbers_without_money_format(schema) == []


def test_numbers_check_detects_a_plain_number():
    falso = {"components": {"schemas": {"X": {"properties": {"a": {"type": "number"}}}}}}
    assert numbers_without_money_format(falso) == ["$.components.schemas.X.properties.a"]


def test_adjust_error_responses_is_idempotent(schema):
    uma_vez = json.loads(json.dumps(schema))
    assert adjust_error_responses(uma_vez) == schema


def test_base_app_openapi_has_error_schemas(client):
    schema = client.get("/openapi.json").json()
    assert {"Erro", "DetalheErro"} <= set(schema["components"]["schemas"])
    assert numbers_without_money_format(schema) == []


def test_adjust_skips_path_level_entries_and_operations_without_input():
    schema = {"paths": {"/x": {"parameters": [], "get": {"responses": {"200": {}}}}}}
    ajustado = adjust_error_responses(schema)
    assert ajustado["paths"]["/x"]["get"]["responses"] == {"200": {}}
    assert ajustado["paths"]["/x"]["parameters"] == []
    assert "Erro" in ajustado["components"]["schemas"]


def test_validation_schemas_are_kept_while_still_referenced():
    ref = {"$ref": f"{REF}HTTPValidationError"}
    schema = {
        "paths": {"/x": {"get": {"responses": {"4XX": {"content": {"a": {"schema": ref}}}}}}},
        "components": {
            "schemas": {
                "HTTPValidationError": {"items": {"$ref": f"{REF}ValidationError"}},
                "ValidationError": {"type": "object"},
            }
        },
    }
    ajustado = adjust_error_responses(schema)
    assert {"HTTPValidationError", "ValidationError"} <= set(ajustado["components"]["schemas"])
