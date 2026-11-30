# Requisitos — [P09] Aceitar pedido e debitar atomicamente (#9)

Issue: [#9](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/9). Requisitos de rastreabilidade: RN02, RN03; RN04 (só o início: pedido EM_PREPARO e máquina PREPARANDO). Milestone: M2 – Fluxo do cliente. Escopo reduzido em 30/11/2026: o teste de pedidos concorrentes com conexões independentes é a issue [#36](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/36). Decisões aplicáveis: [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md) (uma transação), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) itens 5 e 6 (estado atualizado antes; ordem formato → bebida → estado → crédito → estoque), D-4b (preço gravado no pedido), [ADR 0008](../../../docs/adr/0008-controle-de-estados.md) (proposto: enum + tabela de transições), ADRs 0005/0007 (dinheiro). Contratos: publica C-10, C-11; consome C-01, C-02, C-03, C-04, C-05, C-07, C-08, C-09, C-12.

Status: **rascunho para aprovação** (30/11/2026). Nenhum código.

## Introdução
É o centro do fluxo do cliente: o pedido só é aceito com a máquina PRONTA, crédito que cubra o preço e estoque de todos os ingredientes, do açúcar escolhido e do copo (RN02). Ao aceitar, preço e ingredientes saem na mesma transação, o pedido nasce EM_PREPARO e a máquina passa a PREPARANDO (RN03, RN04). Esta issue também cria a tabela de transições de estado usada por [P10], [P11], [P13] e [P15], e a tabela de pedidos.

## Glossário
- **Previsão de término:** instante em que o pedido passa a CONCLUIDO, calculado na aceitação (sugestão do PDF: guardar o horário e calcular o status na consulta).
- **Preço cobrado:** preço vigente no momento da aceitação, gravado no pedido.

## Requisito 1 — Validação e ordem das verificações
Critérios de aceite:
1. `POST /pedidos` DEVE receber `produtoId` (inteiro) e `acucar` (inteiro de 0 a 3); fora disso, 400 `DADOS_INVALIDOS` com `detalhes`.
2. SE a bebida não existir, ENTÃO 404 `PRODUTO_NAO_ENCONTRADO`.
3. SE a máquina não estiver PRONTA, ENTÃO 409 `MAQUINA_OCUPADA` (PREPARANDO), 503 `MAQUINA_EM_MANUTENCAO` ou 503 `LIMPEZA_PENDENTE`.
4. SE o crédito for menor que o preço vigente, ENTÃO 402 `CREDITO_INSUFICIENTE`, com a mensagem do exemplo 6 do PDF ("Crédito de R$ 3,50 não cobre o preço de R$ 7,00.").
5. SE faltar qualquer item do consumo (ingredientes, açúcar escolhido ou copo), ENTÃO 409 `ESTOQUE_INSUFICIENTE`.
6. As verificações DEVEM seguir a ordem 1 → 5. Em qualquer recusa, crédito, estoque, estado e pedidos NÃO DEVEM mudar.

## Requisito 2 — Aceitação atômica (RN03, ADR 0002)
Critérios de aceite:
1. QUANDO o pedido for aceito, O SISTEMA DEVE, numa única transação: debitar o preço do crédito, descontar o consumo do estoque, gravar o pedido EM_PREPARO com o preço cobrado e passar a máquina a PREPARANDO.
2. SE qualquer passo falhar, ENTÃO NADA DEVE ficar gravado.
3. O crédito restante DEVE continuar disponível.
4. O pedido DEVE guardar o preço cobrado; uma mudança de preço posterior NÃO DEVE alterá-lo.
5. O banco DEVE impedir dois pedidos EM_PREPARO ao mesmo tempo.

## Requisito 3 — Tempo
Critérios de aceite:
1. O instante da aceitação DEVE vir do relógio injetado (`Clock`, C-05).
2. `criado_em` DEVE ser o instante truncado no segundo; `previsao_termino` DEVE ser `agora + tempo de preparo`, arredondado para cima no segundo (o pedido nunca conclui antes do tempo da receita).
3. A API DEVE escrever `previsaoTermino` com deslocamento −03:00 e precisão de segundos (C-12).

## Requisito 4 — Controle de estados (ADR 0008)
Critérios de aceite:
1. As transições da máquina DEVEM estar numa única tabela no domínio.
2. SE uma transição não estiver na tabela, ENTÃO o domínio DEVE lançar `EstadoInvalidoError` e NÃO DEVE mudar o estado.
3. Com limpeza pendente, as transições que levariam a PRONTA ao concluir um preparo ou ao sair da manutenção DEVEM levar a AGUARDANDO_LIMPEZA (usado por [P13] e [P15]).

## Requisito 5 — Resposta e documentação
Critérios de aceite:
1. Aceito: 201 com `id`, `produto` (nome), `acucar`, `status` (`EM_PREPARO`), `preco`, `creditoRestante` e `previsaoTermino`, como no exemplo 3 do PDF.
2. A rota DEVE estar no OpenAPI com 201, 400, 402, 404, 409 e 503.

## Fora do escopo
Concluir o preparo e `GET /pedidos/{id}` ([P10]); cancelar ([P11]); teste de concorrência com conexões independentes (#36); limpeza obrigatória ([P15]).
