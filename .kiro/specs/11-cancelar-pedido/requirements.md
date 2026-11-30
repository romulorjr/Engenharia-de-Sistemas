# Requisitos — [P11] Cancelar pedido sem repor ingredientes (#11)

Issue: [#11](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/11). Requisito de rastreabilidade: RN05. Milestone: M2 – Fluxo do cliente. Decisões aplicáveis: D-4b (restitui o preço cobrado, gravado no pedido; o saldo nunca passa de R$ 50,00), D-Q8 (409 `PEDIDO_NAO_CANCELAVEL` para CONCLUIDO ou CANCELADO; 404 para inexistente), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) item 5, [ADR 0008](../../../docs/adr/0008-controle-de-estados.md). Contratos: não publica contrato; consome C-03, C-04, C-05, C-07, C-10, C-11, C-12, C-13.

Status: **rascunho para aprovação** (30/11/2026). Nenhum código.

## Introdução
Enquanto o pedido está EM_PREPARO, o cliente pode cancelá-lo (RN05). O preço volta ao crédito, mas os ingredientes já consumidos não voltam ao estoque, e a máquina volta a PRONTA. Pedido que já terminou não pode ser cancelado: o término é verificado antes (`atualizar_preparo`), então cancelar no instante exato da previsão já encontra o pedido CONCLUIDO.

## Requisito 1 — Cancelamento (RN05)
Critérios de aceite:
1. QUANDO o pedido estiver EM_PREPARO, O SISTEMA DEVE, numa única transação: marcar o pedido CANCELADO com `cancelado_em`, somar ao crédito o preço cobrado no pedido e passar a máquina a PRONTA.
2. O estoque NÃO DEVE mudar.
3. O contador de preparos NÃO DEVE mudar; o cancelamento não conta como conclusão.
4. A restituição DEVE usar o preço gravado no pedido, mesmo que o preço vigente tenha mudado (D-4b).
5. SE qualquer gravação falhar, ENTÃO NADA DEVE mudar.

## Requisito 2 — Não cancelável (D-Q8)
Critérios de aceite:
1. SE o pedido estiver CONCLUIDO ou CANCELADO, ENTÃO 409 `PEDIDO_NAO_CANCELAVEL`, e crédito, estoque, estado e pedido NÃO DEVEM mudar.
2. SE o pedido não existir, ENTÃO 404 `PEDIDO_NAO_ENCONTRADO`; id que não é inteiro: 400 `DADOS_INVALIDOS`.
3. O preparo vencido DEVE ser concluído antes da decisão: em `agora >= previsao_termino`, a resposta é 409; em `agora < previsao_termino`, o cancelamento é aceito.
4. Cancelar duas vezes DEVE restituir o preço uma única vez.

## Requisito 3 — Resposta e documentação
Critérios de aceite:
1. 200 com `id`, `status` (`CANCELADO`), `valorDevolvido` (preço restituído ao crédito, não é troco em dinheiro) e `credito` (saldo depois da restituição).
2. A rota DEVE estar no OpenAPI com 200, 400, 404 e 409, e a descrição DEVE dizer que os ingredientes não voltam ao estoque.

## Fora do escopo
Devolver o crédito em dinheiro (troco, [P08]); relatório (cancelados ficam fora, [P17]).
