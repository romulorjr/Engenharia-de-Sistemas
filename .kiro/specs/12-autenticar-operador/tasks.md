# Tarefas — [P12] Autenticar e autorizar operador

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: parte 1 implementada em 30/11/2026 (PR #40, em `main` desde 30/11); parte 2 em `main` desde 30/11/2026 ([PR #46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46)). Módulo da rota: `api/routes/login.py` (nomes de módulo em inglês).

## Parte 1 — configuração, relógio e token
- [x] 1. `Settings` com as três variáveis obrigatórias, validação e `repr` sem segredos; testes de configuração. _Requisito 1_
- [x] 2. `services/clock.py` (`Clock`, `SystemClock`); `create_app(..., clock=)`; fixtures `clock` (`FakeClock`) e `operator_env`. _Requisito 2_
- [x] 3. `api/auth.py` com `TokenService`; testes unitários do token. _Requisitos 3, 6_
- [x] 4. `.env.example`, `smoke.py`, README (variáveis antes de iniciar), PyJWT no `pyproject.toml`. _Requisito 1.5_
- [x] 5. CI verde (run [46441767771](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46441767771): 254 testes, 100%); números no relatório de qualidade.

## Parte 2 — login e rotas protegidas
- [x] 6. `api/time.py`, `api/schemas.py`; testes. _Requisito 7_
- [x] 7. `api/dependencies.py`, `api/routes/operador.py`, `ROUTERS`, tradutor 401 em `api/errors.py`; `app.state.token_service`. _Requisitos 4, 5_
- [x] 8. Testes de integração do login e da rota protegida; fixture `auth_headers`. _Requisitos 4, 5, 6_
- [x] 9. OpenAPI à mão (`docs/api/openapi.yaml`): `x-status` do login para implementado; README (endpoint implementado); CHANGELOG, CONTEXT, matriz, relatório de qualidade.
