# Requisitos — [P15] Registrar limpeza obrigatória (#15)

Issue: [#15](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/15). Requisito de rastreabilidade: RN07 (inteira desde o re-escopo [#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37)). Milestone: M3 – Operador e manutenção. Decisões aplicáveis: D-4f, [ADR 0008](../../../docs/adr/0008-controle-de-estados.md), [ADR 0004](../../../docs/adr/0004-autenticacao-operador-jwt.md), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md). Contratos: muda o corpo de `estado_apos_conclusao` (C-10, como combinado em #37); consome C-06, C-07, C-13, C-14.

Status: **rascunho** (30/11/2026), revisado junto com o código no mesmo PR; mesclado em `main` pelo [PR #75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75).

## Requisito 1 — Limpeza obrigatória (RN07)
1. QUANDO um preparo concluído levar o contador de preparos desde a última limpeza a 30, A máquina DEVE passar a AGUARDANDO_LIMPEZA, e não a PRONTA.
2. Na 29ª conclusão, a máquina DEVE voltar a PRONTA.
3. Em AGUARDANDO_LIMPEZA, pedido e crédito DEVEM ser recusados com 503 `LIMPEZA_PENDENTE`; o troco continua permitido (RN06).

## Requisito 2 — Registrar a limpeza
1. `POST /operador/limpeza` DEVE zerar o contador SE a máquina estiver em MANUTENCAO; a máquina continua em MANUTENCAO até o operador sair.
2. SE a máquina não estiver em MANUTENCAO, ENTÃO 409 `ESTADO_INVALIDO`, sem alterar o contador.
3. Depois da limpeza, sair da manutenção DEVE levar a PRONTA ([P13]).
4. A rota DEVE exigir o token do operador (401) e o preparo vencido DEVE ser concluído antes (C-07).

## Requisito 3 — Resposta e documentação
1. 200 com `estado` e `preparosDesdeLimpeza`.
2. A rota DEVE estar no OpenAPI com 200, 401 e 409.
