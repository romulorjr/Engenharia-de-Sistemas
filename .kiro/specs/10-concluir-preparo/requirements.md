# Requisitos — [P10] Concluir preparo e controlar estados (#10)

Issue: [#10](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/10). Requisito de rastreabilidade: RN04 (conclusão). Milestone: M2 – Fluxo do cliente. **Escopo reduzido em 30/11/2026** ([#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37)): a passagem para AGUARDANDO_LIMPEZA na 30ª conclusão (RN07) foi para a [P15]; aqui o contador sobe e a máquina volta a PRONTA. Rota `GET /pedidos/{id}` atribuída a esta issue em 29/11/2026, a confirmar pelo responsável. Decisões aplicáveis: sugestão do PDF em RN04 (guardar a previsão e calcular o status na consulta, sem timer), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) item 5 (estado atualizado antes da decisão), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md), [ADR 0006](../../../docs/adr/0006-estrategia-de-testes.md) (relógio falso, sem espera real), [ADR 0008](../../../docs/adr/0008-controle-de-estados.md). Contratos: publica C-13 e o corpo de C-07; consome C-03, C-04, C-05, C-10, C-11, C-12.

Status: **rascunho para aprovação** (30/11/2026). Nenhum código.

## Introdução
O preparo é simulado: não há timer. Cada operação que depende do estado verifica, antes de decidir, se o pedido em preparo já passou da previsão de término e, se passou, conclui o pedido, soma 1 ao contador de preparos e devolve a máquina a PRONTA. A conclusão acontece uma única vez, mesmo com consultas repetidas ou depois de reiniciar a API.

## Requisito 1 — Conclusão no momento certo
Critérios de aceite:
1. QUANDO `agora >= previsao_termino` do pedido EM_PREPARO, O SISTEMA DEVE marcar o pedido CONCLUIDO com `concluido_em = previsao_termino`, somar 1 a `preparos_desde_limpeza` e passar a máquina a `estado_apos_conclusao` (PRONTA na onda 2).
2. ENQUANTO `agora < previsao_termino`, o pedido DEVE continuar EM_PREPARO e a máquina PREPARANDO.
3. As três gravações (pedido, contador, estado) DEVEM estar numa única transação; se uma falhar, NADA DEVE mudar.

## Requisito 2 — Uma única vez
Critérios de aceite:
1. Consultas e operações repetidas depois da previsão NÃO DEVEM somar o contador de novo.
2. QUANDO a API reiniciar depois da previsão, a primeira operação DEVE concluir o pedido uma única vez.
3. Pedido CANCELADO NÃO DEVE contar como conclusão.

## Requisito 3 — Estado atualizado antes da decisão
Critérios de aceite:
1. `atualizar_preparo(uow, agora)` DEVE ser chamada no início de toda operação de serviço que lê ou muda estado, crédito ou pedidos (C-07): `GET /status`, `POST /credito`, `POST /pedidos`, `GET /pedidos/{id}`, `POST /pedidos/{id}/cancelar`, `POST /operador/manutencao` e as do operador que vierem depois.
2. QUANDO um pedido novo chegar depois da previsão do anterior, sem nenhuma consulta no meio, O SISTEMA DEVE aceitá-lo (não `MAQUINA_OCUPADA`).

## Requisito 4 — `GET /pedidos/{id}`
Critérios de aceite:
1. DEVE responder 200 com `id`, `produto`, `acucar`, `status`, `preco` e `previsaoTermino` do pedido, com o status já atualizado.
2. SE o pedido não existir, ENTÃO 404 `PEDIDO_NAO_ENCONTRADO`; id que não é inteiro: 400 `DADOS_INVALIDOS`.
3. DEVE estar no OpenAPI com 200, 400 e 404.

## Requisito 5 — Testes sem espera real
1. Todos os testes de tempo DEVEM usar o relógio falso (`FakeClock.advance`); nenhum `sleep`.

## Fora do escopo
RN07 (30ª conclusão leva a AGUARDANDO_LIMPEZA) e o bloqueio de pedidos nesse estado ([P15]); cancelamento ([P11]); recuperação geral após reinício ([P19]).
