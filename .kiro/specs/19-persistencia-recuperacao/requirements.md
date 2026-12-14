# Requisitos — [P19] Validar persistência e recuperação (#19)

Issue: [#19](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/19). Requisitos de rastreabilidade: ENG-PERSIST ("estoque, crédito, estado da máquina e pedidos devem sobreviver a uma reinicialização da API", PDF seção 3), RN03, RN04. Milestone: M3. Decisões: [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md). Issue só de testes: não muda código de produção.

Status: **rascunho** (30/11/2026), revisado junto com os testes no mesmo PR; mesclado em `main` pelo [PR #79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79).

## Requisito 1 — Reinício preserva tudo
1. QUANDO a aplicação for recriada sobre o mesmo arquivo, estoque, crédito, estado, contador e pedidos DEVEM ser os gravados antes.

## Requisito 2 — Reinício durante o preparo
1. Reiniciar antes da previsão de término DEVE manter o pedido EM_PREPARO e a máquina PREPARANDO; pedidos novos continuam recusados com 409.
2. A primeira operação depois da previsão DEVE concluir o pedido uma única vez, sem descontar insumos de novo.
3. Cancelar depois de reiniciar, antes da previsão, DEVE restituir o preço uma única vez.

## Requisito 3 — Falha e reinício
1. Uma falha no meio da aceitação de um pedido, seguida de reinício, NÃO DEVE deixar pedido, débito de crédito nem consumo de insumos.
