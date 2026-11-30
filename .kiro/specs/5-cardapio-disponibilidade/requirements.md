# Requisitos — [P05] Implementar cardápio e disponibilidade (#5)

Issue: [#5](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/5). Requisitos de rastreabilidade: CAT01, RN10 (parte do cardápio; a alteração de preço é a [P16], #16). Milestone: M2 – Fluxo do cliente. Decisões aplicáveis: D-Q3 (disponibilidade), D-4e e [ADR 0005](../../../docs/adr/0005-representacao-monetaria.md)/[0007](../../../docs/adr/0007-saida-monetaria.md) (dinheiro), [ADR 0002](../../../docs/adr/0002-persistencia-e-atomicidade.md) (unidade de trabalho), resposta 4 da spec da #4 (cardápio como constantes; no banco só o preço). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md) (publica C-08; consome C-01, C-02, C-03, C-04).

Status: **rascunho para aprovação** (30/11/2026). Nenhum código.

## Introdução
O cliente consulta o cardápio antes de pedir. O PDF fixa cinco bebidas, com receita, tempo de preparo e preço inicial (CAT01), e pede que o cardápio diga se cada bebida está disponível, isto é, se há estoque para prepará-la agora (RN10). O preço pode ser alterado pelo operador ([P16]), por isso fica no banco; receitas, nomes e tempos ficam como constantes no domínio.

## Glossário
- **Receita:** ingredientes de uma unidade da bebida, sem açúcar e sem copo.
- **Consumo:** o que um pedido tira do estoque: receita + açúcar escolhido (5 g por porção) + 1 copo.
- **Disponível:** há estoque para o consumo de uma unidade com 0 porção de açúcar (D-Q3).

## Requisito 1 — Cardápio fiel ao PDF
**História:** Como cliente, quero ver as cinco bebidas com os valores do PDF.

Critérios de aceite:
1. O domínio DEVE definir as cinco bebidas com id 1 a 5 na ordem da tabela do PDF, nome, ingredientes (água ml, café g, leite ml, chocolate g) e tempo de preparo em segundos, exatamente como no CAT01.
2. O consumo de um pedido DEVE somar a receita, 5 g de açúcar por porção (0 a 3) e 1 copo.
3. SE um id não corresponder a uma bebida, ENTÃO o domínio DEVE lançar `ProdutoNaoEncontradoError`.

## Requisito 2 — Preço no banco
**História:** Como operador, quero que o preço de cada bebida possa mudar sem migração nova.

Critérios de aceite:
1. Uma migração (`0002`) DEVE criar a tabela de preços e gravar os preços do PDF (R$ 4,00; 4,50; 6,00; 6,50; 7,00) em centavos.
2. O banco DEVE recusar preço menor ou igual a zero e id fora de 1 a 5.
3. Os serviços DEVEM ler e gravar preços só pela unidade de trabalho (`uow.precos`).

## Requisito 3 — Disponibilidade (D-Q3)
**História:** Como cliente, quero saber quais bebidas a máquina consegue preparar agora.

Critérios de aceite:
1. Uma bebida DEVE ter `disponivel: true` QUANDO cada ingrediente da receita tiver quantidade maior ou igual à da receita E houver ao menos 1 copo.
2. O açúcar NÃO DEVE entrar no cálculo (nenhuma receita contém açúcar; a quantidade escolhida é verificada no pedido, [P09]).
3. Crédito e estado da máquina NÃO DEVEM mudar a disponibilidade.

## Requisito 4 — `GET /produtos`
**História:** Como cliente, quero o cardápio pela API.

Critérios de aceite:
1. `GET /produtos` DEVE responder 200 com uma lista das cinco bebidas em ordem de id, cada uma com `id`, `nome`, `preco` (reais, duas casas), `tempoPreparoSegundos` e `disponivel`.
2. O preço exibido DEVE ser o gravado no banco, não a constante do PDF.
3. A rota DEVE ser documentada no OpenAPI com o schema `Produto` e a descrição de disponibilidade de `docs/api/openapi.yaml`.

## Fora do escopo
Alteração de preço ([P16]); alertas de estoque ([P06]); verificação do açúcar escolhido e de crédito ([P09]).
