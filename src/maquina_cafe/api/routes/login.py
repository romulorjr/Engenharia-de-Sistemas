"""Login do operador (RN11, ADR 0004). As demais rotas ``/operador/*`` usam ``Operador``."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import Field

from maquina_cafe.api.auth import TokenService
from maquina_cafe.api.dependencies import get_token_service
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.api.time import format_instant

router = APIRouter(prefix="/operador", tags=["operador"])


class LoginRequest(ApiModel):
    usuario: str = Field(min_length=1, examples=["operador"])
    senha: str = Field(min_length=1, examples=["senha"])


class LoginResponse(ApiModel):
    token: str
    tipo: str = Field(default="Bearer", examples=["Bearer"])
    expira_em: str = Field(examples=["2026-11-30T15:00:00-03:00"])


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Autentica o operador e devolve o token",
    description=(
        "Credenciais configuradas em OPERADOR_USUARIO e OPERADOR_SENHA. O token (JWT HS256) "
        "vale 1 hora e vai no cabeçalho Authorization: Bearer <token> das rotas /operador/*."
    ),
    responses=error_responses("CREDENCIAIS_INVALIDAS"),
)
def login(
    dados: LoginRequest, tokens: Annotated[TokenService, Depends(get_token_service)]
) -> LoginResponse:
    emitido = tokens.login(dados.usuario, dados.senha)
    return LoginResponse(token=emitido.token, expira_em=format_instant(emitido.expires_at))
