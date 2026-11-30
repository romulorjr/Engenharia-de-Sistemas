"""Autenticação do operador por JWT (RN11, ADR 0004).

Credenciais e segredo vêm de ``Settings``; o relógio é injetável, então a
expiração é conferida contra ``Clock`` e não contra a hora do sistema. Senha,
segredo e token nunca são registrados em log nem entram em mensagens de erro.
"""

import hmac
from dataclasses import dataclass
from datetime import datetime, timedelta

import jwt

from maquina_cafe.config import Settings
from maquina_cafe.services.clock import Clock

ALGORITHM = "HS256"
TOKEN_TTL = timedelta(hours=1)
# Tempo conferido em ``verify`` contra o relógio injetável, não contra o do sistema.
DECODE_OPTIONS = {"require": ["sub", "iat", "exp"], "verify_exp": False, "verify_iat": False}


class AuthenticationError(Exception):
    """Base das falhas de autenticação (exceções técnicas, nomes em inglês)."""


class InvalidCredentialsError(AuthenticationError):
    """Usuário ou senha do operador incorretos."""


class InvalidTokenError(AuthenticationError):
    """Token ausente, malformado, adulterado, de outro algoritmo ou expirado."""


@dataclass(frozen=True)
class IssuedToken:
    token: str
    expires_at: datetime


def _equal(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


class TokenService:
    """Emite e confere os tokens do operador."""

    def __init__(self, settings: Settings, clock: Clock) -> None:
        self._settings = settings
        self._clock = clock

    def login(self, usuario: str, senha: str) -> IssuedToken:
        """Confere as credenciais e emite um token válido por ``TOKEN_TTL``."""
        usuario_ok = _equal(usuario, self._settings.operador_usuario)
        senha_ok = _equal(senha, self._settings.operador_senha)
        if not (usuario_ok and senha_ok):
            raise InvalidCredentialsError()
        agora = self._clock.now().replace(microsecond=0)
        expira = agora + TOKEN_TTL
        payload = {"sub": usuario, "iat": int(agora.timestamp()), "exp": int(expira.timestamp())}
        token = jwt.encode(payload, self._settings.jwt_secret, algorithm=ALGORITHM)
        return IssuedToken(token=token, expires_at=expira)

    def verify(self, token: str) -> str:
        """Devolve o usuário do token ou lança ``InvalidTokenError``."""
        try:
            payload = jwt.decode(
                token,
                self._settings.jwt_secret,
                algorithms=[ALGORITHM],
                options=DECODE_OPTIONS,
            )
        except jwt.PyJWTError as exc:
            raise InvalidTokenError() from exc
        expirado = payload["exp"] <= self._clock.now().timestamp()
        if expirado or payload["sub"] != self._settings.operador_usuario:
            raise InvalidTokenError()
        return payload["sub"]
