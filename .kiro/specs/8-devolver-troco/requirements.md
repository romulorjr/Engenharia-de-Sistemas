# Requisitos — [P08] Devolver troco (#8)

Issue: [#8](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/8). Requisito de rastreabilidade: RN06. Milestone: M2 – Fluxo do cliente. Decisões aplicáveis: [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) (`POST /troco` sem erro de estado), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md), ADRs 0005/0007 (dinheiro). Contratos: acrescenta `devolver_troco` a C-09 (domínio) e a C-15 (serviço); consome C-03, C-05, C-07.

Status: **rascunho** (30/11/2026), revisado junto com o código no mesmo PR; mesclado em `main` pelo [PR #60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60).

## Requisito 1 — Troco (RN06)
1. QUANDO o cliente pedir o troco, O SISTEMA DEVE devolver todo o crédito restante e deixar o crédito em zero, numa única transação.
2. Isso DEVE valer em qualquer estado da máquina (PRONTA, PREPARANDO, AGUARDANDO_LIMPEZA, MANUTENCAO), sem erro de estado.
3. Com crédito zero, a resposta DEVE ser 200 com `valorDevolvido` 0.00.
4. O preparo vencido DEVE ser concluído antes (`atualizar_preparo`, C-07), sem efeito no valor devolvido.

## Requisito 2 — Concorrência
1. QUANDO duas solicitações de troco chegarem ao mesmo tempo, a soma dos valores devolvidos DEVE ser igual ao crédito anterior (o saldo não é devolvido duas vezes).

## Requisito 3 — Resposta e documentação
1. 200 com `valorDevolvido` e `credito` (0.00), em reais com duas casas, como no exemplo 7 do PDF.
2. A rota DEVE estar no OpenAPI com a resposta 200 e o exemplo do PDF.
