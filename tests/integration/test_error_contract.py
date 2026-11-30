"""ENG-API (#18), ADR 0003 e adendo de 29/11: o envelope de erro via HTTP.

As rotas de teste existem só aqui; nenhuma rota do PDF é criada na #18.
"""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

from maquina_cafe.api.app import create_app
from maquina_cafe.api.errors import ERROR_MAP, MENSAGEM_ERRO_INTERNO
from maquina_cafe.api.money import ReaisEntrada
from maquina_cafe.domain.errors import DomainError, SaldoInsuficienteError

ERRO_INTERNO = {"erro": "ERRO_INTERNO", "mensagem": MENSAGEM_ERRO_INTERNO}


class PedidoTeste(BaseModel):
    acucar: int = Field(ge=0, le=3)
    valor: ReaisEntrada


@pytest.fixture
def app(settings) -> FastAPI:
    app = create_app(settings)
    chamadas = {"servico": 0}
    app.state.chamadas = chamadas

    def criar(pedido: PedidoTeste) -> dict:
        chamadas["servico"] += 1
        return {"acucar": pedido.acucar, "centavos": pedido.valor}

    def item(item_id: int) -> dict:
        return {"item_id": item_id}

    def consulta(quantidade: int) -> dict:
        return {"quantidade": quantidade}

    def falha() -> dict:
        raise RuntimeError("segredo SELECT * FROM maquina")

    def http_inesperado() -> dict:
        raise StarletteHTTPException(status_code=418, headers={"X-Teste": "1"})

    def dominio_sem_mapa() -> dict:
        raise DomainError()

    app.add_api_route("/teste/pedido", criar, methods=["POST"])
    app.add_api_route("/teste/item/{item_id}", item, methods=["GET"])
    app.add_api_route("/teste/consulta", consulta, methods=["GET"])
    app.add_api_route("/teste/falha", falha, methods=["GET"])
    app.add_api_route("/teste/http", http_inesperado, methods=["GET"])
    app.add_api_route("/teste/dominio-sem-mapa", dominio_sem_mapa, methods=["GET"])
    return app


@pytest.fixture
def client(app) -> TestClient:
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.mark.parametrize(
    ("exc_class", "status", "codigo"),
    [(cls, status, codigo) for cls, (status, codigo) in ERROR_MAP.items()],
    ids=[codigo for _, codigo in ERROR_MAP.values()],
)
def test_error_contract(settings, exc_class, status, codigo):
    """Cada linha do ADR 0003: status, envelope exato e Content-Type."""
    app = create_app(settings)
    exc = exc_class()

    def levantar() -> dict:
        raise exc

    app.add_api_route("/teste/dominio", levantar, methods=["GET"])
    with TestClient(app) as client:
        resposta = client.get("/teste/dominio")
    assert resposta.status_code == status
    assert resposta.headers["content-type"] == "application/json"
    assert resposta.json() == {"erro": codigo, "mensagem": exc.mensagem}


def test_custom_domain_message_reaches_the_body(settings):
    """Exemplo 6 do PDF: a mensagem montada pelo serviço chega intacta."""
    app = create_app(settings)

    def levantar() -> dict:
        raise SaldoInsuficienteError(saldo_centavos=350, preco_centavos=700)

    app.add_api_route("/teste/saldo", levantar, methods=["POST"])
    with TestClient(app) as client:
        resposta = client.post("/teste/saldo")
    assert resposta.status_code == 402
    assert resposta.json() == {
        "erro": "CREDITO_INSUFICIENTE",
        "mensagem": "Crédito de R$ 3,50 não cobre o preço de R$ 7,00.",
    }


def test_unmapped_domain_error_becomes_internal_error(client, caplog):
    with caplog.at_level(logging.ERROR, logger="maquina_cafe.api.errors"):
        resposta = client.get("/teste/dominio-sem-mapa")
    assert resposta.status_code == 500
    assert resposta.json() == ERRO_INTERNO
    assert "DomainError" in caplog.text


@pytest.mark.parametrize(
    ("corpo", "detalhes", "mensagem"),
    [
        (
            {},
            [
                {"campo": "acucar", "motivo": "CAMPO_OBRIGATORIO"},
                {"campo": "valor", "motivo": "CAMPO_OBRIGATORIO"},
            ],
            "Dados inválidos: 2 problemas encontrados.",
        ),
        (
            {"acucar": 4, "valor": 10},
            [{"campo": "acucar", "motivo": "ACIMA_DO_MAXIMO"}],
            "Dados inválidos: 'acucar' está acima do máximo permitido.",
        ),
        (
            {"acucar": -1, "valor": 10},
            [{"campo": "acucar", "motivo": "ABAIXO_DO_MINIMO"}],
            "Dados inválidos: 'acucar' está abaixo do mínimo permitido.",
        ),
        (
            {"acucar": "dois", "valor": 10},
            [{"campo": "acucar", "motivo": "TIPO_INVALIDO"}],
            "Dados inválidos: 'acucar' tem tipo inválido.",
        ),
        (
            {"acucar": 1.5, "valor": 10},
            [{"campo": "acucar", "motivo": "TIPO_INVALIDO"}],
            "Dados inválidos: 'acucar' tem tipo inválido.",
        ),
        (
            {"acucar": 2, "valor": 10.505},
            [{"campo": "valor", "motivo": "CASAS_DECIMAIS"}],
            "Dados inválidos: 'valor' tem mais de duas casas decimais.",
        ),
        (
            [],
            [{"campo": "corpo", "motivo": "TIPO_INVALIDO"}],
            "Dados inválidos: 'corpo' tem tipo inválido.",
        ),
    ],
)
def test_validation_errors_return_400(client, corpo, detalhes, mensagem):
    """Partições inválidas do corpo: 400 com detalhes exatos, nunca 422."""
    resposta = client.post("/teste/pedido", json=corpo)
    assert resposta.status_code == 400
    assert resposta.json() == {
        "erro": "DADOS_INVALIDOS",
        "mensagem": mensagem,
        "detalhes": detalhes,
    }


def test_malformed_json_is_reported_on_corpo(client):
    resposta = client.post(
        "/teste/pedido", content=b'{"acucar": ', headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 400
    assert resposta.json() == {
        "erro": "DADOS_INVALIDOS",
        "mensagem": "Dados inválidos: 'corpo' não é um JSON válido.",
        "detalhes": [{"campo": "corpo", "motivo": "JSON_INVALIDO"}],
    }


def test_missing_body_is_reported_on_corpo(client):
    resposta = client.post("/teste/pedido")
    assert resposta.status_code == 400
    assert resposta.json()["detalhes"] == [{"campo": "corpo", "motivo": "CAMPO_OBRIGATORIO"}]


def test_path_and_query_errors_return_400(client):
    caminho = client.get("/teste/item/abc")
    assert caminho.status_code == 400
    assert caminho.json()["detalhes"] == [{"campo": "item_id", "motivo": "TIPO_INVALIDO"}]
    consulta = client.get("/teste/consulta")
    assert consulta.status_code == 400
    assert consulta.json()["detalhes"] == [{"campo": "quantidade", "motivo": "CAMPO_OBRIGATORIO"}]


def test_validation_detalhes_structure(client):
    """Cada item tem só ``campo`` e ``motivo``; sem texto livre."""
    resposta = client.post("/teste/pedido", json={"acucar": "x", "valor": "y"})
    for detalhe in resposta.json()["detalhes"]:
        assert set(detalhe) == {"campo", "motivo"}


def test_rejected_request_does_not_call_service(app, client):
    """A rota (que chamaria o serviço) não roda quando a validação falha."""
    assert client.post("/teste/pedido", json={"acucar": 9, "valor": 1}).status_code == 400
    assert app.state.chamadas["servico"] == 0
    valido = client.post("/teste/pedido", json={"acucar": 2, "valor": 10})
    assert valido.status_code == 200
    assert valido.json() == {"acucar": 2, "centavos": 1000}
    assert app.state.chamadas["servico"] == 1


def test_framework_errors_use_envelope(client):
    nao_encontrado = client.get("/nao-existe")
    assert nao_encontrado.status_code == 404
    assert nao_encontrado.json() == {
        "erro": "NAO_ENCONTRADO",
        "mensagem": "Recurso não encontrado.",
    }

    metodo = client.delete("/teste/item/1")
    assert metodo.status_code == 405
    assert metodo.json() == {
        "erro": "METODO_NAO_PERMITIDO",
        "mensagem": "Método não permitido nesta rota.",
    }
    assert "GET" in metodo.headers["allow"]


def test_other_http_errors_keep_status_and_headers(client):
    resposta = client.get("/teste/http")
    assert resposta.status_code == 418
    assert resposta.headers["x-teste"] == "1"
    assert resposta.json() == {
        "erro": "ERRO_HTTP",
        "mensagem": "Não foi possível atender à requisição.",
    }


def test_internal_error_hides_details_and_logs(client, caplog):
    """500 com corpo fixo; tipo, mensagem e rastreamento só no log."""
    with caplog.at_level(logging.ERROR, logger="maquina_cafe.api.errors"):
        resposta = client.get("/teste/falha")
    assert resposta.status_code == 500
    assert resposta.json() == ERRO_INTERNO
    for vazamento in ("segredo", "SELECT", "RuntimeError", "Traceback", "falha"):
        assert vazamento not in resposta.text
    registro = next(r for r in caplog.records if r.name == "maquina_cafe.api.errors")
    assert registro.getMessage() == "Erro não previsto em GET /teste/falha"
    assert registro.exc_info is not None
    assert "RuntimeError: segredo SELECT * FROM maquina" in caplog.text
    assert "Traceback" in caplog.text
