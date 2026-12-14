# Design — [P12] Autenticar e autorizar operador

Requisitos: [requirements.md](requirements.md). Status: **rascunho para revisão**, 30/11/2026; revisado e mesclado em `main` com o código ([PR #40](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/40) e [PR #46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46), 30/11/2026).

## Componentes
| Arquivo | Parte | Conteúdo |
|---|---|---|
| `src/maquina_cafe/config.py` | 1 | `Settings(operador_usuario, operador_senha, jwt_secret, database_url)`; senha e segredo com `repr=False`; validação em `__post_init__`; `from_env` junta ausentes e vazias numa só mensagem |
| `src/maquina_cafe/services/clock.py` | 1 | `Clock` (Protocol, `now() -> datetime` com fuso), `SystemClock` (UTC) — contrato C-05 |
| `src/maquina_cafe/api/auth.py` | 1 | `AuthenticationError`, `InvalidCredentialsError`, `InvalidTokenError`; `IssuedToken(token, expires_at)`; `TokenService(settings, clock)` com `login(usuario, senha) -> IssuedToken` e `verify(token) -> str` |
| `src/maquina_cafe/api/app.py` | 1, 2 | `create_app(settings=None, *, clock=None)`; `app.state.clock` (parte 1); `app.state.token_service` e inclusão de `ROUTERS` (parte 2) |
| `src/maquina_cafe/api/time.py` | 2 | `API_TIMEZONE` (UTC−03:00 fixo), `format_instant(dt) -> str` — contrato C-12 |
| `src/maquina_cafe/api/schemas.py` | 2 | `ApiModel` (alias `camelCase`, `populate_by_name`) — contrato C-04 |
| `src/maquina_cafe/api/dependencies.py` | 2 | `bearer = HTTPBearer(auto_error=False)`, `get_clock`, `get_token_service`, `require_operator`, `Operador = Annotated[str, Depends(require_operator)]` — contratos C-05, C-06 |
| `src/maquina_cafe/api/routes/__init__.py` | 2 | `ROUTERS` (tupla de routers incluídos por `create_app`) — contrato C-04 |
| `src/maquina_cafe/api/routes/operador.py` | 2 | `router` com prefixo `/operador`; `POST /login` |
| `src/maquina_cafe/api/errors.py` | 2 | `AUTH_ERRORS` e tradutor: as duas exceções viram 401 com `WWW-Authenticate: Bearer`; códigos no catálogo de `error_responses` |

Exceções de autenticação são técnicas e ficam em inglês, em `api/`, como decidido no ADR 0004 e na Nomenclatura (28/11).

## Token
- `login`: compara usuário e senha com `hmac.compare_digest` (sempre as duas comparações, para o tempo não revelar qual errou). `iat` = relógio truncado em segundos; `exp = iat + 3600`.
- `verify`: `jwt.decode(..., algorithms=["HS256"], options={"require": ["sub", "iat", "exp"], "verify_exp": False, "verify_iat": False})` e depois `exp <= clock.now()` → inválido. A expiração é conferida contra o relógio injetável, não contra o do sistema; por isso o PyJWT não confere `exp` nem `iat` sozinho. `sub` precisa ser igual ao usuário configurado (trocar o usuário invalida tokens antigos, como trocar o segredo).
- Qualquer `PyJWTError` vira `InvalidTokenError`, sem a mensagem original.

## HTTP (parte 2)
`POST /operador/login`
- Requisição `LoginRequest(usuario: str, senha: str)`, ambos com `min_length=1`.
- 200 `LoginResponse(token, tipo="Bearer", expira_em)` → JSON `{"token", "tipo", "expiraEm"}`; `expiraEm` por `format_instant`.
- 401 `CREDENCIAIS_INVALIDAS` "Usuário ou senha inválidos."; 400 `DADOS_INVALIDOS`.

Rotas protegidas declaram o parâmetro `operador: Operador`. Sem cabeçalho, ou com esquema diferente de Bearer, o `HTTPBearer(auto_error=False)` entrega `None` e a dependência lança `InvalidTokenError`; isso mantém o envelope do ADR 0003 em vez da resposta padrão do FastAPI.

## Ambiente
- `.env.example` com os três marcadores.
- `scripts/ci/smoke.py` define valores só de teste para as três variáveis quando não estão no ambiente.
- README: as três variáveis antes de `uvicorn`, em bash e PowerShell.

## Testes
| Teste | Parte | Verifica | Requisito |
|---|---|---|---|
| `test_settings_lists_every_missing_required_variable` | 1 | erro nomeia as três ausentes | 1.2 |
| `test_settings_rejects_empty_value` (4 variáveis × 3 valores) | 1 | vazia ou só espaços | 1.3 |
| `test_settings_rejects_short_secret`, `..._accepts_secret_of_exactly_32_bytes` | 1 | limite de 32 bytes (31 recusado, 32 aceito, inclusive com acento) | 1.4 |
| `test_settings_repr_hides_password_and_secret` | 1 | `repr` sem senha e segredo | 1.5 |
| `test_create_app_refuses_to_start_without_operator_variables` | 1 | `create_app()` falha sem as variáveis | 1.2 |
| `test_create_app_uses_system_clock_unless_given` | 1 | relógio padrão e injetado | 2.1 |
| `test_login_issues_hs256_token_valid_for_one_hour` | 1 | algoritmo, `sub`, `iat`, `exp − iat = 3600` | 3.1 |
| `test_login_rejects_wrong_credentials` | 1 | senha errada, usuário errado, vazios, maiúscula | 3.2 |
| `test_verify_returns_operator_until_expiry` | 1 | válido em 3599 s, inválido em 3600 s | 3.3 |
| `test_verify_rejects_invalid_tokens` (8 casos), `test_tampered_payload_is_rejected` | 1 | outro segredo, HS512, `none`, sem `exp`, sem `sub`, outro usuário, lixo, vazio, payload trocado | 3.4 |
| `test_login_returns_bearer_token_and_expiry` | 2 | 200, campos, `expiraEm` = relógio + 1 h em −03:00 | 4.1, 7.1, 7.2 |
| `test_login_with_wrong_credentials_returns_401` | 2 | 401, envelope, `WWW-Authenticate` | 4.2 |
| `test_login_validates_body` | 2 | 400 | 4.3 |
| `test_protected_route_without_valid_token_returns_401` | 2 | sem cabeçalho, Basic, Bearer vazio, malformado | 5.2 |
| `test_protected_route_accepts_token_until_it_expires` | 2 | 200 e 401 depois de 3600 s | 5.1, 5.2 |
| `test_secrets_never_reach_logs_or_bodies` | 2 | senha, segredo e token fora de logs e corpos | 6.1 |
| `test_openapi_documents_login_and_its_401` | 2 | OpenAPI com 200, 400, 401 e exemplo | 5.3 |
| `test_format_instant` | 2 | conversão para −03:00 e segundos | 7.1 |

Cobertura esperada: 100% de linhas e ramos do código da issue.

## Riscos
| Risco | Mitigação |
|---|---|
| Parte 1 sozinha exige as três variáveis: quem rodar a API localmente precisa defini-las | README e `.env.example` atualizados na parte 1 |
| PyJWT conferindo `iat` pela hora do sistema e quebrando testes com relógio falso | `verify_iat: False`; conferência própria pelo relógio |
| Dependência nova (PyJWT 2.15.1) | Fixada com `==` (ADR 0006); testada localmente e na CI |
