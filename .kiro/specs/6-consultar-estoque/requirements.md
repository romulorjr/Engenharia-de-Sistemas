# Requisitos — [P06] Consultar estoque e alertas (#6)

Issue: [#6](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/6). Requisitos de rastreabilidade: EST01 (níveis, capacidades e alertas), RN11 (rota do operador). Milestone: M3 – Operador e manutenção. Decisões aplicáveis: [ADR 0004](../../../docs/adr/0004-autenticacao-operador-jwt.md) (token), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md). Contratos: consome C-01, C-03, C-04, C-06.

Status: **rascunho** (30/11/2026), revisado junto com o código no mesmo PR; revisado no [PR #67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67) e mesclado em `main` pelo [PR #73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73).

## Requisito 1 — Níveis (EST01)
1. `GET /operador/estoque` DEVE listar os seis reservatórios, na ordem do EST01 (`agua`, `cafe`, `leite`, `chocolate`, `acucar`, `copos`), com `item`, `atual` e `capacidade`.
2. Os valores DEVEM vir do banco (estoque atual) e do domínio (capacidade).

## Requisito 2 — Alertas (EST01)
1. `nivelBaixo` DEVE ser verdadeiro só quando `atual` estiver **estritamente abaixo** do limiar do EST01: água 400 ml, café 100 g, leite 200 ml, chocolate 80 g, açúcar 60 g, copos 10.
2. No limiar exato, `nivelBaixo` DEVE ser falso.

## Requisito 3 — Acesso (RN11)
1. A rota DEVE exigir o token do operador; sem token válido, 401 `NAO_AUTORIZADO` (exemplo 8 do PDF).

## Requisito 4 — Documentação
1. Formato do exemplo 9 do PDF: `{"reservatorios": [{"item", "atual", "capacidade", "nivelBaixo"}]}`, no OpenAPI com `bearerAuth` e as respostas 200 e 401.
