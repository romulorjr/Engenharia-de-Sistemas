# Requisitos — [P14] Reabastecer reservatórios (#14)

Issue: [#14](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/14). Requisito de rastreabilidade: RN09; EST01 (capacidades). Milestone: M3 – Operador e manutenção. Decisões aplicáveis: D-4f (409 `ESTADO_INVALIDO` para o operador no estado errado), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) (422 `CAPACIDADE_EXCEDIDA`), [ADR 0004](../../../docs/adr/0004-autenticacao-operador-jwt.md) (token), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md). Contratos: consome C-01, C-03, C-04, C-05, C-06, C-07, C-14 e o formato de reservatório da [P06].

Status: **rascunho** (30/11/2026), escrito junto com a parte 1 (domínio). A parte 2 (rota) só começa depois da [P06] e da [P13]. Em `main`: parte 1 no [PR #51](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/51) e parte 2 no [PR #74](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/74).

## Introdução
O PDF pede uma rota que "repõe um ingrediente (apenas em manutenção)" e a regra RN09: reabastecer só em MANUTENCAO e nunca acima da capacidade máxima. O corpo não é definido pelo PDF ("os nomes e formatos podem variar, desde que documentados"). Esta spec usa a quantidade a acrescentar, porque só assim a recusa por excesso de capacidade (422, tabela do PDF) pode acontecer: "encher até o máximo" nunca passaria da capacidade.

## Requisito 1 — Só em manutenção (RN09, D-4f)
1. QUANDO a máquina estiver em MANUTENCAO, O SISTEMA DEVE somar a quantidade ao reservatório indicado.
2. SE a máquina estiver em outro estado, ENTÃO O SISTEMA DEVE responder 409 `ESTADO_INVALIDO`, e o estoque NÃO DEVE mudar.
3. O estado DEVE ser atualizado antes da decisão (`atualizar_preparo`, C-07).

## Requisito 2 — Capacidade (RN09, EST01)
1. O resultado DEVE poder chegar a exatamente a capacidade do EST01.
2. SE a soma passar da capacidade, ENTÃO O SISTEMA DEVE responder 422 `CAPACIDADE_EXCEDIDA`, sem reposição parcial, e o estoque NÃO DEVE mudar.
3. A ordem das verificações DEVE ser: token (401) → corpo (400) → estado (409) → capacidade (422).

## Requisito 3 — Entrada
1. O corpo DEVE ter `item` (um dos seis do EST01: `agua`, `cafe`, `leite`, `chocolate`, `acucar`, `copos`) e `quantidade` (inteiro maior que zero, na unidade do item: ml, g ou unidades).
2. Item fora da lista, quantidade zero, negativa, não inteira ou ausente: 400 `DADOS_INVALIDOS` com `detalhes`.

## Requisito 4 — Acesso, resposta e documentação
1. A rota DEVE exigir o token do operador (401 `NAO_AUTORIZADO`).
2. 200 com o reservatório depois da reposição: `item`, `atual`, `capacidade`, `nivelBaixo` (formato do exemplo 9 do PDF, [P06]).
3. A reposição DEVE ser gravada numa única unidade de trabalho e sobreviver a um reinício.
4. A rota DEVE estar no OpenAPI com `bearerAuth` e as respostas 200, 400, 401, 409 e 422.

## Fora do escopo
Repor vários itens numa chamada; histórico de reposições.
