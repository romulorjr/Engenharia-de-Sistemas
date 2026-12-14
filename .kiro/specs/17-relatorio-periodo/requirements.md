# Requisitos — [P17] Consultar relatório por período (#17)

Issue: [#17](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/17). Requisito de rastreabilidade: RN12. Milestone: M3 – Operador e manutenção. Decisões aplicáveis: D-4c e D-Q6 (período), D-4b (preço cobrado), ADRs 0003, 0004, 0005, 0007. Contratos: acrescenta `list_concluidos` ao `PedidoRepository` (C-11); consome C-06, C-07, C-12.

Status: **rascunho** (30/11/2026), revisado junto com o código no mesmo PR; mesclado em `main` pelo [PR #77](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/77).

## Requisito 1 — Conteúdo (RN12)
1. O relatório DEVE trazer quantidade vendida e faturamento, total e por bebida, no período.
2. DEVEM contar só pedidos CONCLUIDO, pelo instante de conclusão e pelo preço cobrado no pedido; EM_PREPARO e CANCELADO NÃO DEVEM contar.
3. Um preparo vencido DEVE ser concluído antes da consulta (C-07), para entrar no relatório.
4. `porBebida` DEVE listar só as bebidas vendidas no período, em ordem de id.

## Requisito 2 — Período (D-4c, D-Q6)
1. `from` e `to` DEVEM ser obrigatórios e inclusivos.
2. DEVEM aceitar ISO 8601 com data e hora, com ou sem fuso; sem fuso, America/Sao_Paulo (−03:00); `Z` e deslocamentos explícitos aceitos.
3. Data sem hora, valor inválido ou ausente: 400 `DADOS_INVALIDOS` com `detalhes` (`FORMATO_INVALIDO`, `CAMPO_OBRIGATORIO`).
4. `from` posterior a `to`: 400 `DADOS_INVALIDOS` sem `detalhes` ("O parâmetro 'from' deve ser anterior ou igual a 'to'.").
5. A resposta DEVE repetir `from` e `to` efetivos, com −03:00 (C-12).

## Requisito 3 — Acesso e documentação
1. A rota DEVE exigir o token do operador (401).
2. A rota DEVE estar no OpenAPI com 200, 400 e 401 e o formato dos parâmetros.
