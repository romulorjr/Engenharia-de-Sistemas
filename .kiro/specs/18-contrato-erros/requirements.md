# Requisitos — #18 Padronizar validação e erros da API

Issue: [#18](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/18). Requisito de rastreabilidade: ENG-API. Milestone: M2 – Fluxo do cliente (veio de M1 em 28/11/2026, [#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31)). Decisões aplicáveis: [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) e seu adendo de 29/11 (envelope, mapeamento HTTP, 405, 500, `detalhes`), [ADR 0005](../../../docs/adr/0005-representacao-monetaria.md) (centavos internos, entrada), [ADR 0007](../../../docs/adr/0007-saida-monetaria.md) (saída), nomes de exceção de 28/11 ([CONTEXT, Nomenclatura](../../../docs/CONTEXT.md#nomenclatura-naming)).

Status: **aprovada** pelo responsável em 29/11/2026 (rascunho de 28/11). Implementação depois da confirmação da proteção de `main` (#27) pelo responsável. Implementada no [PR #32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32), mesclado em `main` em 30/11/2026.

## Introdução
Todas as rotas do PDF (#5 a #17) vão devolver erros e valores em dinheiro. Esta spec cria o contrato comum: envelope de erro, conversão da validação do FastAPI de 422 para 400, exceções de domínio com o mapeamento único para HTTP, conversão de dinheiro entre reais (JSON) e centavos (interno) e a documentação disso no OpenAPI. Não cria nenhuma rota do PDF: os testes usam rotas de teste montadas só para eles.

## Glossário
- **Envelope:** corpo JSON `{"erro": "CODIGO", "mensagem": "texto"}` com `"detalhes": [...]` opcional.
- **Código (`erro`):** identificador estável do erro, como `CREDITO_INSUFICIENTE`.
- **Motivo:** código estável, de uma lista fechada, que explica por que um campo foi rejeitado na validação (ex.: `CASAS_DECIMAIS`).
- **Exceção de domínio:** exceção lançada por domínio ou serviços quando uma regra RNxx é violada; não conhece HTTP.
- **Reais:** valor monetário no JSON, número com até duas casas decimais.

## Requisito 1 — Envelope único
**História:** Como cliente da API, quero todos os erros no mesmo formato, para tratá-los de um jeito só.

Critérios de aceite:
1. Toda resposta de erro DEVE ter corpo JSON no envelope e `Content-Type: application/json`.
2. Isso DEVE valer para exceções de domínio, erros de validação, rota inexistente (404 `NAO_ENCONTRADO`) e método não permitido (405 `METODO_NAO_PERMITIDO`, com o cabeçalho `Allow` preservado).
3. SE ocorrer uma exceção não prevista, ENTÃO O SISTEMA DEVE responder 500 `ERRO_INTERNO` com a mensagem fixa "Erro interno. Tente novamente.", sem `detalhes`, sem rastreamento, tipo ou mensagem da exceção, e DEVE registrar tipo, mensagem, rastreamento, método e caminho no log.

## Requisito 2 — Validação gera 400
**História:** Como cliente, quero saber qual campo está errado e por quê, com o código 400 previsto no PDF.

Critérios de aceite:
1. QUANDO o corpo, um parâmetro de caminho ou de consulta for inválido (campo ausente, tipo errado, JSON malformado, valor fora dos limites), O SISTEMA DEVE responder 400 `DADOS_INVALIDOS`, e nunca a resposta 422 padrão do FastAPI.
2. `detalhes` DEVE ser uma lista de objetos com exatamente `campo` e `motivo`, sem outros campos e sem texto livre. `motivo` DEVE pertencer à lista fechada do design.
3. A `mensagem` do envelope DEVE descrever o problema por extenso quando houver um, e informar a quantidade quando houver vários.
4. SE a requisição for rejeitada na validação, ENTÃO nenhum serviço DEVE ser chamado e nada DEVE ser gravado.

## Requisito 3 — Exceções de domínio
**História:** Como desenvolvedor de um serviço, quero lançar uma exceção com nome do domínio, sem pensar em HTTP.

Critérios de aceite:
1. O domínio DEVE ter uma exceção base e uma subclasse por condição de domínio da tabela do ADR 0003, com os nomes decididos em 28/11 e 29/11/2026 (tabela do design).
2. Cada exceção DEVE carregar uma `mensagem` em português, igual aos exemplos do PDF quando houver (ex.: "A máquina está preparando outra bebida.").
3. Domínio e serviços NÃO DEVEM importar FastAPI nem conhecer status HTTP (verificado por `tests/unit/test_architecture.py`).

## Requisito 4 — Mapeamento único para HTTP
**História:** Como revisor, quero ver em um só lugar qual exceção vira qual status e código.

Critérios de aceite:
1. O mapeamento exceção → (status HTTP, `erro`) DEVE existir em um único módulo de `api/`, igual à tabela do ADR 0003.
2. SE alguma subclasse da exceção base não estiver mapeada, ENTÃO um teste DEVE falhar.
3. Cada linha do mapeamento DEVE ter um teste de integração (`test_error_contract`).

## Requisito 5 — Dinheiro na API
**História:** Como cliente, quero enviar e receber reais com duas casas, como nos exemplos do PDF, sem erro de arredondamento.

Critérios de aceite:
1. Campos monetários de entrada DEVEM aceitar número JSON finito, não negativo, com até duas casas decimais e menor que R$ 1 trilhão (10¹⁴ centavos), e entregá-lo à aplicação como centavos inteiros.
2. SE o valor tiver mais de duas casas, for negativo, booleano, texto, nulo, `NaN`, infinito ou maior que o limite, ENTÃO O SISTEMA DEVE responder 400 `DADOS_INVALIDOS` com o `campo` e o `motivo` correspondentes.
3. Campos monetários de saída DEVEM aparecer no corpo como número com exatamente duas casas (`4.50`, `0.00`), em rotas comuns do FastAPI (`response_model`), sem auxiliar por rota (ADR 0007). Um teste DEVE conferir isso no texto bruto da resposta.
4. Na API, `float` DEVE ser usado só para dinheiro; um teste DEVE falhar se algum `type: number` do OpenAPI não tiver `multipleOf: 0.01`.
5. O OpenAPI DEVE descrever os campos monetários como `type: number` com `multipleOf: 0.01`, descrição e exemplo.
6. A limitação conhecida da entrada (literais com mais de 15 algarismos significativos são arredondados pelo parser JSON antes da validação; ADR 0007) DEVE estar documentada e fica fora do escopo.

## Requisito 6 — OpenAPI dos erros
**História:** Como integrante que documenta a API (#21), quero o OpenAPI coerente com o que a API devolve.

Critérios de aceite:
1. O OpenAPI NÃO DEVE listar a resposta 422 padrão do FastAPI nem o schema `HTTPValidationError`; rotas com parâmetros ou corpo DEVEM listar 400 com o schema `Erro`.
2. O schema de `detalhes` DEVE publicar `motivo` como `enum` com a lista fechada.
3. O SISTEMA DEVE oferecer um auxiliar que monta a seção `responses` de uma rota a partir dos códigos `erro` que ela pode devolver, com um exemplo por código.
4. Uma resposta 422 declarada pela própria rota (ex.: `CAPACIDADE_EXCEDIDA`, #14) DEVE permanecer no OpenAPI.

## Requisito 7 — Documentação
Critérios de aceite:
1. README (seção Códigos de erro), CHANGELOG, CONTEXT, matriz de rastreabilidade, relatório de qualidade, contribuições e diagrama de arquitetura DEVEM ser atualizados no PR da implementação. ADR 0007 e o adendo ao ADR 0003 foram escritos em 29/11, antes do código.

## Fora do escopo
Rotas do PDF (#5 a #17); a autenticação e suas exceções, em inglês, na #12, que usará o mesmo registro de mapeamento; um parser JSON próprio (limitação do Requisito 5.6); coleção Postman (#21).
