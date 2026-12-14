# Requisitos — [P12] Autenticar e autorizar operador

Issue: [#12](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/12). Regra: RN11. Milestone: M3 – Operador e manutenção. Decisão aplicável: [ADR 0004](../../../docs/adr/0004-autenticacao-operador-jwt.md) (aceito), D-4d. Contratos publicados: C-04, C-05, C-06, C-12 ([docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md)).

Status: **rascunho para revisão no PR da parte 1**, 30/11/2026; revisado e mesclado em `main` com o código ([PR #40](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/40) e [PR #46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46)). Escrita junto com o código porque a #12 não tinha spec; o ADR 0004 já fixava as decisões. Implementação em duas partes, pelo limite de 400 linhas por PR de código (src, tests, scripts e configuração):
- **Parte 1** (`feature/autenticar-operador`): configuração obrigatória, relógio injetável, emissão e conferência do token. Requisitos 1, 2, 3 e 6.
- **Parte 2** (`feature/autenticar-operador-rotas`, depois do merge da parte 1): `POST /operador/login`, dependência das rotas protegidas, tradução para 401, formato dos instantes. Requisitos 4, 5 e 7.

## Requisito 1 — Credenciais e segredo por ambiente
1. O SISTEMA DEVE ler `OPERADOR_USUARIO`, `OPERADOR_SENHA` e `JWT_SECRET` do ambiente.
2. SE alguma delas estiver ausente, ENTÃO a aplicação NÃO DEVE iniciar, e o erro DEVE nomear todas as ausentes.
3. SE alguma estiver definida e vazia (ou só com espaços), ENTÃO a aplicação NÃO DEVE iniciar, e o erro DEVE nomeá-la.
4. SE `JWT_SECRET` tiver menos de 32 bytes em UTF-8, ENTÃO a aplicação NÃO DEVE iniciar.
5. O repositório NÃO DEVE conter valores reais; `.env.example` traz só marcadores. A senha e o segredo NÃO DEVEM aparecer na representação textual da configuração.

## Requisito 2 — Relógio injetável
1. Serviços e API DEVEM obter a hora atual por um relógio (`Clock`) recebido por `create_app`, com o relógio do sistema como padrão.
2. Os testes DEVEM controlar o tempo por um relógio falso, sem esperas reais.

## Requisito 3 — Token
1. QUANDO usuário e senha forem iguais aos configurados, O SISTEMA DEVE emitir um JWT HS256 com `sub` (usuário), `iat` e `exp = iat + 3600 s`.
2. SE usuário ou senha forem diferentes, ENTÃO O SISTEMA DEVE recusar com erro de credenciais, comparando em tempo constante.
3. O SISTEMA DEVE aceitar o token até antes de `exp`, pelo relógio injetável, e recusá-lo a partir de `exp`.
4. O SISTEMA DEVE recusar token malformado, com outra assinatura, de algoritmo diferente de HS256 (inclusive `none`), sem `sub`, `iat` ou `exp`, ou com `sub` diferente do usuário configurado.

## Requisito 4 — Login (parte 2)
1. `POST /operador/login` com `{"usuario", "senha"}` DEVE responder 200 `{"token", "tipo": "Bearer", "expiraEm"}`.
2. Credenciais erradas DEVEM responder 401 `CREDENCIAIS_INVALIDAS` com `WWW-Authenticate: Bearer`.
3. Corpo inválido (campo ausente ou vazio) DEVE responder 400 `DADOS_INVALIDOS` (ADR 0003).

## Requisito 5 — Rotas protegidas (parte 2)
1. As rotas `/operador/*`, exceto o login, DEVEM exigir `Authorization: Bearer <token>` por uma dependência única.
2. Token ausente, com outro esquema, malformado, inválido ou expirado DEVE responder 401 `{"erro": "NAO_AUTORIZADO", "mensagem": "Token ausente ou inválido."}` (exemplo 8 do PDF) com `WWW-Authenticate: Bearer`.
3. O Swagger DEVE mostrar o botão "Authorize" para o esquema Bearer nas rotas protegidas.

## Requisito 6 — Sigilo
1. Senha, segredo e token NÃO DEVEM aparecer em logs nem em corpos de resposta de erro.

## Requisito 7 — Instantes e modelos da API (parte 2; contratos C-04 e C-12)
1. Instantes na API DEVEM ser escritos com precisão de segundos e deslocamento explícito de Brasília (`2026-11-30T15:00:00-03:00`).
2. Modelos da API DEVEM usar `camelCase` no JSON e `snake_case` no Python.

## Fora do escopo
Logout, revogação, refresh token, mais de um operador, perfis.
