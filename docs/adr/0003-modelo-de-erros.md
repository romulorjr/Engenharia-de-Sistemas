# ADR 0003 — Modelo de erros e mapeamento HTTP

Data: 25/11/2026. Status: **Aceito** (todas as linhas confirmadas pelo responsável em 26/11/2026). [Adendo de 29/11/2026](#adendo-de-29112026): códigos 405 e 500 e formato de `detalhes`.
Requisitos: ENG-API, RN01, RN02, RN05, RN08, RN09, RN11, RN12. Issues: #18, #7, #9, #11, #12, #13, #14, #15, #17. Decisões do responsável de 25 e 26/11/2026: D-4a, D-4b, D-4c, D-4f, D-Q6, D-Q7 e D-Q8, registradas em [requisitos](../requisitos.md#decisões-de-interpretação-25112026).

## Contexto
O PDF sugere códigos HTTP (página 4) e mostra erros no formato `{"erro": "...", "mensagem": "..."}` (páginas 6–7). O FastAPI, por padrão, responde erros de validação com 422 e `{"detail": [...]}`, o que contradiz o 400 do PDF e o 422 reservado para reabastecimento acima da capacidade.

## Decisão
1. **Envelope único.** Toda resposta de erro é JSON `{"erro": "CODIGO", "mensagem": "texto para pessoas"}`, com `"detalhes": [...]` opcional para erros de campo. Vale também para erros do framework (rota inexistente, método não permitido, validação).
2. **Validação gera 400.** `RequestValidationError` do FastAPI/Pydantic vira 400 `DADOS_INVALIDOS`, não 422.
3. **Serviços não conhecem HTTP.** Serviços e domínio lançam exceções de domínio (por exemplo, `CreditoInsuficiente`). Um único conjunto de handlers em `api/` traduz exceção → status + `erro`.
4. **503 só para o cliente.** 503 indica que a máquina está indisponível para o cliente (MANUTENCAO ou AGUARDANDO_LIMPEZA). Operação do operador no estado errado gera 409 `ESTADO_INVALIDO` (decisão 4f).
5. **Estado atualizado antes da decisão.** Preparo vencido é concluído antes de verificar o estado (RN04), para que um pedido feito após o término não receba `MAQUINA_OCUPADA`.
6. **Ordem das verificações.** Em `POST /pedidos`: formato e açúcar (400) → bebida existe (404) → estado (409/503) → crédito (402) → estoque (409), na ordem em que RN02 lista as condições. Em `POST /credito`: formato e denominação (400) → estado (409/503) → limite de R$ 50 (400).

## Mapeamento
| Situação | Rotas | HTTP | `erro` | Fonte |
|---|---|---|---|---|
| Bebida inexistente | `POST /pedidos`, `PUT /operador/produtos/{id}/preco` | 404 | `PRODUTO_NAO_ENCONTRADO` | PDF |
| Pedido inexistente | `GET /pedidos/{id}`, `POST /pedidos/{id}/cancelar` | 404 | `PEDIDO_NAO_ENCONTRADO` | PDF, por analogia |
| Rota inexistente | qualquer | 404 | `NAO_ENCONTRADO` | envelope |
| Dados inválidos: açúcar fora de 0–3, valor fora das denominações, mais de duas casas decimais, preço ≤ 0, campo ausente ou de tipo errado, `from`/`to` ausente, inválido, só com data ou com `from` posterior a `to` | várias | 400 | `DADOS_INVALIDOS` | PDF; D-4c, D-4e, D-Q6 |
| Inserção que levaria o crédito acima de R$ 50,00 (rejeitada inteira; saldo inalterado) | `POST /credito` | 400 | `LIMITE_CREDITO_EXCEDIDO` | PDF "valor de crédito não aceito"; D-4b, D-Q7 |
| Crédito insuficiente | `POST /pedidos` | 402 | `CREDITO_INSUFICIENTE` | PDF |
| Estoque ou copo insuficiente | `POST /pedidos` | 409 | `ESTOQUE_INSUFICIENTE` | PDF |
| Máquina PREPARANDO | `POST /pedidos`, `POST /credito` | 409 | `MAQUINA_OCUPADA` | PDF; D-4a |
| Máquina em MANUTENCAO | `POST /pedidos`, `POST /credito` | 503 | `MAQUINA_EM_MANUTENCAO` | PDF; D-4a, D-4f |
| Máquina AGUARDANDO_LIMPEZA | `POST /pedidos`, `POST /credito` | 503 | `LIMPEZA_PENDENTE` | PDF; D-4a, D-4f |
| Token ausente, inválido ou expirado | `/operador/*`, exceto login | 401 | `NAO_AUTORIZADO` | PDF; D-4d |
| Usuário ou senha incorretos | `POST /operador/login` | 401 | `CREDENCIAIS_INVALIDAS` | [ADR 0004](0004-autenticacao-operador-jwt.md) |
| Operador no estado errado: reabastecer ou limpar fora de MANUTENCAO; entrar em manutenção fora de PRONTA/AGUARDANDO_LIMPEZA; sair sem estar em MANUTENCAO | `/operador/estoque/reabastecer`, `/operador/limpeza`, `/operador/manutencao` | 409 | `ESTADO_INVALIDO` | D-4f |
| Reabastecimento acima da capacidade | `POST /operador/estoque/reabastecer` | 422 | `CAPACIDADE_EXCEDIDA` | PDF |
| Cancelar pedido que não está EM_PREPARO (CONCLUIDO ou CANCELADO); saldo e estoque inalterados | `POST /pedidos/{id}/cancelar` | 409 | `PEDIDO_NAO_CANCELAVEL` | D-Q8 |

`POST /troco` não tem erro de estado: RN06 permite o troco a qualquer momento. A alteração de preço não tem restrição de estado, porque RN10 não define nenhuma.

## Consequências
- Handlers de exceção em `api/` e uma hierarquia pequena de exceções de domínio.
- `test_error_contract` (#18) verifica envelope, status e `erro` de cada linha da tabela.
- Cada rota declara suas respostas de erro no OpenAPI (`responses=` do FastAPI), com exemplo (#21).
- O README resume esta tabela; mudanças aqui exigem atualizar README e OpenAPI no mesmo PR.

## Alternativas consideradas
| Alternativa | Motivo da rejeição |
|---|---|
| Padrão do FastAPI (422 e `detail`) | Contradiz o 400 do PDF e o formato `erro`/`mensagem` dos exemplos |
| RFC 9457 (`application/problem+json`) | Acrescenta campos sem ganho para o escopo; diverge dos exemplos do PDF |
| 503 também para o operador no estado errado | Rejeitado pela D-4f: o operador controla o estado; 503 fica para indisponibilidade ao cliente |
| 409 para crédito em qualquer estado diferente de PRONTA | Permitido pela D-4a, mas a resposta diferiria de `POST /pedidos` no mesmo estado. O responsável confirmou em 26/11/2026 os códigos de `POST /pedidos` |

## Adendo de 29/11/2026
Aprovado pelo responsável (respostas 2 e 4 do PR #32). Acrescenta linhas e define o formato de `detalhes`; não altera as decisões acima.

| Situação | Rotas | HTTP | `erro` | Regras |
|---|---|---|---|---|
| Método HTTP não permitido na rota | qualquer | 405 | `METODO_NAO_PERMITIDO` | Mantém o cabeçalho `Allow` |
| Erro não previsto (qualquer exceção que não seja de domínio nem de validação) | qualquer | 500 | `ERRO_INTERNO` | `mensagem` fixa e genérica: "Erro interno. Tente novamente."; sem `detalhes`. O corpo **nunca** contém rastreamento, tipo da exceção, mensagem original, SQL, caminho de arquivo ou configuração. Esses detalhes vão só para o log, com `logging.exception` (tipo, mensagem, rastreamento, método e caminho da requisição) |

**Formato de `detalhes`.** Usado só nos erros de validação da requisição (400 `DADOS_INVALIDOS` gerado pela validação). É uma lista de objetos com exatamente dois campos, sem texto livre:
- `campo`: nome do campo como aparece na requisição, sem a origem (`body`, `query`, `path`); campos aninhados unidos por ponto; `"corpo"` quando o problema é o corpo inteiro (ausente ou JSON malformado);
- `motivo`: código de uma lista fechada, em maiúsculas (ex.: `CAMPO_OBRIGATORIO`, `CASAS_DECIMAIS`). A lista fica na spec da #18 e é publicada como `enum` no OpenAPI; acrescentar um motivo exige atualizar o `enum` e os testes.

O texto para pessoas fica em `mensagem` do envelope: com um problema, descreve-o por extenso; com vários, informa a quantidade. Erros de domínio que levam a 400 (ex.: denominação de crédito não aceita, RN01) não têm `detalhes`.

Os nomes das exceções de domínio correspondentes a cada código estão na [spec da #18](../../.kiro/specs/18-contrato-erros/design.md#exceções-de-domínio), conforme a Nomenclatura de 28/11/2026.
