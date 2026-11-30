"""RN11, ADR 0004 (#12): emissão e conferência do token do operador."""

import jwt
import pytest

from maquina_cafe.api.auth import (
    TOKEN_TTL,
    InvalidCredentialsError,
    InvalidTokenError,
    TokenService,
)


@pytest.fixture
def tokens(settings, clock) -> TokenService:
    return TokenService(settings, clock)


def test_login_issues_hs256_token_valid_for_one_hour(tokens, settings, clock):
    emitido = tokens.login(settings.operador_usuario, settings.operador_senha)
    assert jwt.get_unverified_header(emitido.token)["alg"] == "HS256"
    payload = jwt.decode(
        emitido.token,
        settings.jwt_secret,
        algorithms=["HS256"],
        options={"verify_exp": False, "verify_iat": False},
    )
    assert payload["sub"] == settings.operador_usuario
    assert payload["exp"] - payload["iat"] == 3600
    assert payload["iat"] == int(clock.now().timestamp())
    assert emitido.expires_at == clock.now() + TOKEN_TTL


@pytest.mark.parametrize(
    ("usuario", "senha"),
    [("operador", "errada"), ("outro", "senha-de-teste"), ("", ""), ("Operador", "senha-de-teste")],
)
def test_login_rejects_wrong_credentials(tokens, usuario, senha):
    with pytest.raises(InvalidCredentialsError):
        tokens.login(usuario, senha)


def test_verify_returns_operator_until_expiry(tokens, settings, clock):
    token = tokens.login(settings.operador_usuario, settings.operador_senha).token
    assert tokens.verify(token) == settings.operador_usuario
    clock.advance(3599)
    assert tokens.verify(token) == settings.operador_usuario
    clock.advance(1)
    with pytest.raises(InvalidTokenError):
        tokens.verify(token)


def _forge(settings, *, secret=None, algorithm="HS256", **claims):
    base = {"sub": settings.operador_usuario, "iat": 1, "exp": 4102444800}
    payload = {**base, **claims}
    payload = {k: v for k, v in payload.items() if v is not None}
    return jwt.encode(payload, secret or settings.jwt_secret, algorithm=algorithm)


@pytest.mark.parametrize(
    "caso",
    ["outro_segredo", "hs512", "sem_exp", "sem_sub", "outro_usuario", "lixo", "vazio", "alg_none"],
)
def test_verify_rejects_invalid_tokens(tokens, settings, caso):
    """Assinatura, algoritmo, claims obrigatórias e usuário são conferidos."""
    token = {
        "outro_segredo": lambda: _forge(settings, secret="x" * 40),
        "hs512": lambda: _forge(settings, algorithm="HS512"),
        "sem_exp": lambda: _forge(settings, exp=None),
        "sem_sub": lambda: _forge(settings, sub=None),
        "outro_usuario": lambda: _forge(settings, sub="intruso"),
        "lixo": lambda: "nao.e.jwt",
        "vazio": lambda: "",
        "alg_none": lambda: jwt.encode(
            {"sub": settings.operador_usuario, "iat": 1, "exp": 4102444800}, None, algorithm="none"
        ),
    }[caso]()
    with pytest.raises(InvalidTokenError):
        tokens.verify(token)


def test_tampered_payload_is_rejected(tokens, settings):
    cabecalho, _, assinatura = tokens.login(
        settings.operador_usuario, settings.operador_senha
    ).token.split(".")
    outro_payload = _forge(settings, sub="intruso").split(".")[1]
    with pytest.raises(InvalidTokenError):
        tokens.verify(f"{cabecalho}.{outro_payload}.{assinatura}")
