# Requisitos — [P07] Inserir crédito e validar limites (#7)

Issue: [#7](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/7). Requisito de rastreabilidade: RN01; `GET /status` (rota do PDF sem issue própria, atribuída a esta issue em 29/11/2026, a confirmar pelo responsável). Milestone: M2 – Fluxo do cliente. Decisões aplicáveis: D-4a (crédito só em PRONTA), D-4b e D-Q7 (inserção acima de R$ 50,00 rejeitada inteira, 400 `LIMITE_CREDITO_EXCEDIDO`), D-4e e ADRs [0005](../../../docs/adr/0005-representacao-monetaria.md)/[0007](../../../docs/adr/0007-saida-monetaria.md) (dinheiro), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) item 6 (ordem: formato e denominação → estado → limite), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md). Contratos: publica C-09, C-15 e o esboço de C-07; consome C-01, C-03, C-04, C-05.

Status: **rascunho para aprovação** (30/11/2026). Nenhum código.

## Introdução
O cliente insere dinheiro antes de pedir (RN01). Só seis valores são aceitos e o saldo não passa de R$ 50,00. Pelas decisões de 25 e 26/11, o crédito só entra com a máquina PRONTA, e uma inserção que passaria do limite é recusada inteira. Esta issue também entrega `GET /status` (estado e crédito) e o esboço de `atualizar_preparo`, que a [P10] completa.

## Requisito 1 — Denominações (RN01)
Critérios de aceite:
1. O SISTEMA DEVE aceitar só R$ 0,50, 1,00, 2,00, 5,00, 10,00 e 20,00 (50, 100, 200, 500, 1000 e 2000 centavos).
2. SE o valor tiver formato inválido (tipo errado, ausente, negativo, mais de duas casas, não finito), ENTÃO O SISTEMA DEVE responder 400 `DADOS_INVALIDOS` com `detalhes` (validação da #18).
3. SE o valor tiver formato válido mas não for uma das seis denominações, ENTÃO O SISTEMA DEVE responder 400 `DADOS_INVALIDOS` sem `detalhes`, com mensagem que lista os valores aceitos, e o saldo NÃO DEVE mudar.

## Requisito 2 — Estado (D-4a)
Critérios de aceite:
1. O SISTEMA DEVE aceitar crédito só com a máquina PRONTA.
2. SE a máquina estiver PREPARANDO, ENTÃO 409 `MAQUINA_OCUPADA`; MANUTENCAO, 503 `MAQUINA_EM_MANUTENCAO`; AGUARDANDO_LIMPEZA, 503 `LIMPEZA_PENDENTE`. O saldo NÃO DEVE mudar.
3. O estado DEVE ser atualizado antes da verificação (`atualizar_preparo`, ADR 0003 item 5): depois da [P10], um preparo vencido conclui antes e o crédito é aceito.

## Requisito 3 — Limite (D-4b, D-Q7)
Critérios de aceite:
1. O saldo DEVE poder chegar a exatamente R$ 50,00.
2. SE a inserção levar o saldo acima de R$ 50,00, ENTÃO O SISTEMA DEVE responder 400 `LIMITE_CREDITO_EXCEDIDO`, sem aceitação parcial, e o saldo NÃO DEVE mudar.
3. A ordem das verificações DEVE ser: formato e denominação → estado → limite.

## Requisito 4 — Persistência e atomicidade
Critérios de aceite:
1. Cada inserção DEVE ler e gravar o saldo numa única unidade de trabalho.
2. O saldo DEVE sobreviver a um reinício da aplicação.

## Requisito 5 — `GET /status`
Critérios de aceite:
1. `GET /status` DEVE responder 200 com `estado` (um dos quatro do PDF) e `credito` (reais, duas casas).
2. O estado exibido DEVE ser o atualizado por `atualizar_preparo`.

## Requisito 6 — Documentação
1. `POST /credito` e `GET /status` DEVEM estar no OpenAPI com os valores aceitos, exemplos e os erros 400, 409 e 503.

## Fora do escopo
Troco (`POST /troco`, [P08], que acrescenta `devolver_troco` ao serviço desta issue); conclusão do preparo ([P10]).
