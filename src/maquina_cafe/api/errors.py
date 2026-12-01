"""Contrato de erros da API (ADR 0003 e adendo de 29/11/2026).

Único lugar que traduz exceções em respostas HTTP. Toda resposta de erro usa o
envelope ``{"erro", "mensagem", "detalhes"?}``; ``detalhes`` só aparece em erros
de validação da requisição, como lista de ``{campo, motivo}``.
"""

import logging
from collections.abc import Iterable, Mapping, Sequence
from enum import StrEnum
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, ConfigDict
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import Response

from maquina_cafe.api.auth import AuthenticationError, InvalidCredentialsError, InvalidTokenError
from maquina_cafe.api.responses import MoneyJSONResponse
from maquina_cafe.domain import errors as domain

logger = logging.getLogger(__name__)


class Motivo(StrEnum):
    """Por que um campo foi recusado na validação (lista fechada)."""

    CAMPO_OBRIGATORIO = "CAMPO_OBRIGATORIO"
    JSON_INVALIDO = "JSON_INVALIDO"
    TIPO_INVALIDO = "TIPO_INVALIDO"
    ABAIXO_DO_MINIMO = "ABAIXO_DO_MINIMO"
    ACIMA_DO_MAXIMO = "ACIMA_DO_MAXIMO"
    CASAS_DECIMAIS = "CASAS_DECIMAIS"
    VALOR_NAO_FINITO = "VALOR_NAO_FINITO"
    FORMATO_INVALIDO = "FORMATO_INVALIDO"
    VALOR_INVALIDO = "VALOR_INVALIDO"


MOTIVO_TEXTO: Mapping[Motivo, str] = {
    Motivo.CAMPO_OBRIGATORIO: "é obrigatório",
    Motivo.JSON_INVALIDO: "não é um JSON válido",
    Motivo.TIPO_INVALIDO: "tem tipo inválido",
    Motivo.ABAIXO_DO_MINIMO: "está abaixo do mínimo permitido",
    Motivo.ACIMA_DO_MAXIMO: "está acima do máximo permitido",
    Motivo.CASAS_DECIMAIS: "tem mais de duas casas decimais",
    Motivo.VALOR_NAO_FINITO: "não é um número finito",
    Motivo.FORMATO_INVALIDO: "tem formato inválido",
    Motivo.VALOR_INVALIDO: "é inválido",
}


class DetalheErro(BaseModel):
    """Um problema de validação: o campo e o motivo, sem texto livre."""

    model_config = ConfigDict(extra="forbid")

    campo: str
    motivo: Motivo


class Erro(BaseModel):
    """Envelope único de erro."""

    erro: str
    mensagem: str
    detalhes: list[DetalheErro] | None = None


ERROR_MAP: Mapping[type[domain.DomainError], tuple[int, str]] = {
    domain.DadosInvalidosError: (400, "DADOS_INVALIDOS"),
    domain.LimiteCreditoExcedidoError: (400, "LIMITE_CREDITO_EXCEDIDO"),
    domain.SaldoInsuficienteError: (402, "CREDITO_INSUFICIENTE"),
    domain.ProdutoNaoEncontradoError: (404, "PRODUTO_NAO_ENCONTRADO"),
    domain.PedidoNaoEncontradoError: (404, "PEDIDO_NAO_ENCONTRADO"),
    domain.EstoqueInsuficienteError: (409, "ESTOQUE_INSUFICIENTE"),
    domain.MaquinaOcupadaError: (409, "MAQUINA_OCUPADA"),
    domain.EstadoInvalidoError: (409, "ESTADO_INVALIDO"),
    domain.PedidoNaoCancelavelError: (409, "PEDIDO_NAO_CANCELAVEL"),
    domain.CapacidadeExcedidaError: (422, "CAPACIDADE_EXCEDIDA"),
    domain.MaquinaEmManutencaoError: (503, "MAQUINA_EM_MANUTENCAO"),
    domain.LimpezaPendenteError: (503, "LIMPEZA_PENDENTE"),
}

AUTH_ERRORS: Mapping[type[AuthenticationError], tuple[str, str]] = {
    InvalidTokenError: ("NAO_AUTORIZADO", "Token ausente ou inválido."),
    InvalidCredentialsError: ("CREDENCIAIS_INVALIDAS", "Usuário ou senha inválidos."),
}
"""Exemplo 8 do PDF para ``NAO_AUTORIZADO``; ambos respondem 401 (ADR 0004)."""

MENSAGEM_ERRO_INTERNO = "Erro interno. Tente novamente."
HTTP_ERRORS: Mapping[int, tuple[str, str]] = {
    404: ("NAO_ENCONTRADO", "Recurso não encontrado."),
    405: ("METODO_NAO_PERMITIDO", "Método não permitido nesta rota."),
}
HTTP_ERROR_FALLBACK = ("ERRO_HTTP", "Não foi possível atender à requisição.")

_ORIGENS = {"body", "query", "path", "header", "cookie"}
_TIPOS_PYDANTIC: Mapping[str, Motivo] = {
    "missing": Motivo.CAMPO_OBRIGATORIO,
    "json_invalid": Motivo.JSON_INVALIDO,
    "int_from_float": Motivo.TIPO_INVALIDO,
    "greater_than": Motivo.ABAIXO_DO_MINIMO,
    "greater_than_equal": Motivo.ABAIXO_DO_MINIMO,
    "less_than": Motivo.ACIMA_DO_MAXIMO,
    "less_than_equal": Motivo.ACIMA_DO_MAXIMO,
}


def error_body(erro: str, mensagem: str, detalhes: Sequence[DetalheErro] = ()) -> dict[str, Any]:
    """Corpo do envelope; ``detalhes`` só aparece quando há itens."""
    envelope = Erro(erro=erro, mensagem=mensagem, detalhes=list(detalhes) or None)
    return envelope.model_dump(mode="json", exclude_none=True)


def lookup_domain_error(exc: domain.DomainError) -> tuple[int, str] | None:
    """Status e código da exceção, procurando também nas classes base."""
    for cls in type(exc).__mro__:
        if cls in ERROR_MAP:
            return ERROR_MAP[cls]
    return None


def field_name(loc: Sequence[int | str], error_type: str) -> str:
    """Nome do campo sem a origem; ``corpo`` para o corpo inteiro."""
    if error_type == "json_invalid":
        return "corpo"
    partes = list(loc)
    if partes and partes[0] in _ORIGENS:
        partes = partes[1:]
    return ".".join(str(parte) for parte in partes) or "corpo"


def reason_for(error_type: str) -> Motivo:
    """Motivo correspondente a um tipo de erro do Pydantic ou dos validadores do projeto."""
    if error_type in Motivo.__members__:
        return Motivo(error_type)
    if error_type in _TIPOS_PYDANTIC:
        return _TIPOS_PYDANTIC[error_type]
    if error_type.endswith(("_type", "_parsing")):
        return Motivo.TIPO_INVALIDO
    return Motivo.VALOR_INVALIDO


def validation_details(errors: Iterable[Mapping[str, Any]]) -> list[DetalheErro]:
    """Um ``DetalheErro`` por erro de validação, na ordem do Pydantic."""
    return [
        DetalheErro(
            campo=field_name(erro.get("loc", ()), erro["type"]),
            motivo=reason_for(erro["type"]),
        )
        for erro in errors
    ]


def validation_message(detalhes: Sequence[DetalheErro]) -> str:
    """Texto do envelope: o problema por extenso, ou a quantidade quando há vários."""
    if len(detalhes) == 1:
        detalhe = detalhes[0]
        return f"Dados inválidos: '{detalhe.campo}' {MOTIVO_TEXTO[detalhe.motivo]}."
    return f"Dados inválidos: {len(detalhes)} problemas encontrados."


def internal_error_response() -> MoneyJSONResponse:
    """Resposta 500 fixa: nada da exceção vai para o corpo."""
    return MoneyJSONResponse(error_body("ERRO_INTERNO", MENSAGEM_ERRO_INTERNO), status_code=500)


async def handle_domain_error(request: Request, exc: domain.DomainError) -> Response:
    encontrado = lookup_domain_error(exc)
    if encontrado is None:
        logger.error(
            "Exceção de domínio sem mapeamento HTTP: %s em %s %s",
            type(exc).__name__,
            request.method,
            request.url.path,
        )
        return internal_error_response()
    status, codigo = encontrado
    return MoneyJSONResponse(error_body(codigo, exc.mensagem), status_code=status)


async def handle_auth_error(request: Request, exc: AuthenticationError) -> Response:
    codigo, mensagem = AUTH_ERRORS.get(type(exc), AUTH_ERRORS[InvalidTokenError])
    return MoneyJSONResponse(
        error_body(codigo, mensagem), status_code=401, headers={"WWW-Authenticate": "Bearer"}
    )


async def handle_validation_error(request: Request, exc: RequestValidationError) -> Response:
    detalhes = validation_details(exc.errors())
    corpo = error_body("DADOS_INVALIDOS", validation_message(detalhes), detalhes)
    return MoneyJSONResponse(corpo, status_code=400)


async def handle_http_error(request: Request, exc: StarletteHTTPException) -> Response:
    codigo, mensagem = HTTP_ERRORS.get(exc.status_code, HTTP_ERROR_FALLBACK)
    return MoneyJSONResponse(
        error_body(codigo, mensagem), status_code=exc.status_code, headers=exc.headers
    )


async def handle_unexpected_error(request: Request, exc: Exception) -> Response:
    logger.exception("Erro não previsto em %s %s", request.method, request.url.path, exc_info=exc)
    return internal_error_response()


def register_error_handlers(app: FastAPI) -> None:
    """Registra os tradutores de exceção da aplicação."""
    app.add_exception_handler(domain.DomainError, handle_domain_error)
    app.add_exception_handler(AuthenticationError, handle_auth_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, handle_http_error)
    app.add_exception_handler(Exception, handle_unexpected_error)


def _error_catalog() -> dict[str, tuple[int, str]]:
    """Código ``erro`` → (status, mensagem de exemplo), para o OpenAPI."""
    catalogo = {codigo: (status, cls().mensagem) for cls, (status, codigo) in ERROR_MAP.items()}
    catalogo["CREDITO_INSUFICIENTE"] = (
        402,
        domain.SaldoInsuficienteError(saldo_centavos=350, preco_centavos=700).mensagem,
    )
    for status, (codigo, mensagem) in HTTP_ERRORS.items():
        catalogo[codigo] = (status, mensagem)
    for codigo, mensagem in AUTH_ERRORS.values():
        catalogo[codigo] = (401, mensagem)
    catalogo["ERRO_INTERNO"] = (500, MENSAGEM_ERRO_INTERNO)
    return catalogo


ERROR_CATALOG: Mapping[str, tuple[int, str]] = _error_catalog()


def error_responses(*codigos: str) -> dict[int | str, dict[str, Any]]:
    """Seção ``responses=`` de uma rota a partir dos códigos ``erro`` que ela devolve."""
    desconhecidos = [codigo for codigo in codigos if codigo not in ERROR_CATALOG]
    if desconhecidos:
        raise ValueError(f"Códigos de erro desconhecidos: {', '.join(desconhecidos)}.")
    respostas: dict[int | str, dict[str, Any]] = {}
    for codigo in codigos:
        status, mensagem = ERROR_CATALOG[codigo]
        resposta = respostas.setdefault(
            status, {"model": Erro, "description": "", "content": {"application/json": {}}}
        )
        exemplos = resposta["content"]["application/json"].setdefault("examples", {})
        exemplos[codigo] = {"summary": codigo, "value": error_body(codigo, mensagem)}
        resposta["description"] = "Erros: " + ", ".join(exemplos)
    return respostas
