"""Configuração da aplicação, lida de variáveis de ambiente.

Variáveis documentadas em ``.env.example``. A aplicação não lê arquivos
``.env``: os valores vêm do ambiente do processo. Credenciais do operador e
segredo do token são obrigatórios (ADR 0004) e nunca aparecem no ``repr``.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Self

DATABASE_URL_ENV = "MAQUINA_CAFE_DATABASE_URL"
OPERADOR_USUARIO_ENV = "OPERADOR_USUARIO"
OPERADOR_SENHA_ENV = "OPERADOR_SENHA"
JWT_SECRET_ENV = "JWT_SECRET"
DEFAULT_DATABASE_URL = "sqlite:///maquina_cafe.db"
JWT_SECRET_MIN_BYTES = 32


class InvalidSettingsError(ValueError):
    """Variável de ambiente ausente ou com valor inválido."""


@dataclass(frozen=True)
class Settings:
    """Configuração imutável da aplicação.

    ``database_url`` é a URL do banco no formato do SQLAlchemy (usada a partir
    da #4). ``operador_usuario``, ``operador_senha`` e ``jwt_secret`` vêm de
    ``OPERADOR_USUARIO``, ``OPERADOR_SENHA`` e ``JWT_SECRET`` (#12).
    """

    operador_usuario: str
    operador_senha: str = field(repr=False)
    jwt_secret: str = field(repr=False)
    database_url: str = DEFAULT_DATABASE_URL

    def __post_init__(self) -> None:
        if not self.operador_usuario.strip() or not self.operador_senha:
            raise InvalidSettingsError("Usuário e senha do operador não podem ser vazios.")
        if len(self.jwt_secret.encode("utf-8")) < JWT_SECRET_MIN_BYTES:
            raise InvalidSettingsError(
                f"{JWT_SECRET_ENV} precisa de pelo menos {JWT_SECRET_MIN_BYTES} bytes."
            )

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> Self:
        """Cria a configuração a partir de ``environ`` (padrão: ``os.environ``).

        Variáveis obrigatórias ausentes e variáveis definidas com valor vazio
        (ou só espaços) geram um único ``InvalidSettingsError`` que nomeia todas.
        """
        env = os.environ if environ is None else environ
        nomes = (OPERADOR_USUARIO_ENV, OPERADOR_SENHA_ENV, JWT_SECRET_ENV, DATABASE_URL_ENV)
        vazias = [nome for nome in nomes if nome in env and not env[nome].strip()]
        ausentes = [nome for nome in nomes[:3] if nome not in env]
        problemas = [f"{nome} não pode ser vazia" for nome in vazias]
        if ausentes:
            problemas.append("variáveis obrigatórias ausentes: " + ", ".join(ausentes))
        if problemas:
            raise InvalidSettingsError("Configuração inválida: " + "; ".join(problemas) + ".")
        return cls(
            operador_usuario=env[OPERADOR_USUARIO_ENV],
            operador_senha=env[OPERADOR_SENHA_ENV],
            jwt_secret=env[JWT_SECRET_ENV],
            database_url=env.get(DATABASE_URL_ENV, DEFAULT_DATABASE_URL),
        )
