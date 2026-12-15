# Requisitos — [P16] Alterar preço de bebida (#16)

Issue: [#16](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/16). Requisito de rastreabilidade: RN10 (preço). Milestone: M3 – Operador e manutenção. Decisões aplicáveis: D-4e e ADRs 0005/0007 (reais com duas casas), D-4f (sem restrição de estado), D-4b (pedidos guardam o preço cobrado), [ADR 0004](../../../docs/adr/0004-autenticacao-operador-jwt.md). Contratos: consome C-06, C-08.

Status: **rascunho** (30/11/2026), revisado junto com o código no mesmo PR; mesclado em `main` pelo [PR #76](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/76).

## Requisito 1 — Alteração (RN10)
1. `PUT /operador/produtos/{id}/preco` DEVE gravar o novo preço da bebida, em qualquer estado da máquina (D-4f).
2. O preço DEVE ser maior que zero; zero: 400 `DADOS_INVALIDOS` ("O preço deve ser maior que zero."); negativo, mais de duas casas, tipo errado ou ausente: 400 `DADOS_INVALIDOS` com `detalhes`.
3. SE a bebida não existir, ENTÃO 404 `PRODUTO_NAO_ENCONTRADO`; id não inteiro: 400.
4. O novo preço DEVE valer para `GET /produtos` e para os pedidos seguintes; pedidos já aceitos mantêm o preço cobrado (D-4b).

## Requisito 2 — Acesso, resposta e documentação
1. A rota DEVE exigir o token do operador (401).
2. 200 com a bebida no formato de `GET /produtos` (`id`, `nome`, `preco`, `tempoPreparoSegundos`, `disponivel`).
3. A rota DEVE estar no OpenAPI com 200, 400, 401 e 404.
