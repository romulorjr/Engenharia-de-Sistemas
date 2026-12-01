"""Dependências do FastAPI compartilhadas pelas rotas (contratos C-04 a C-06).

Os objetos vêm de ``app.state``, preenchido por ``create_app``.
"""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from maquina_cafe.api.auth import InvalidTokenError, TokenService
from maquina_cafe.services.clock import Clock

bearer = HTTPBearer(
    auto_error=False,
    description="Token obtido em POST /operador/login (JWT HS256, 1 hora, ADR 0004).",
)


def get_clock(request: Request) -> Clock:
    return request.app.state.clock


def get_token_service(request: Request) -> TokenService:
    return request.app.state.token_service


def require_operator(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    tokens: Annotated[TokenService, Depends(get_token_service)],
) -> str:
    """Exige ``Authorization: Bearer <token>`` válido; devolve o usuário do operador."""
    if credentials is None:
        raise InvalidTokenError()
    return tokens.verify(credentials.credentials)


Operador = Annotated[str, Depends(require_operator)]
