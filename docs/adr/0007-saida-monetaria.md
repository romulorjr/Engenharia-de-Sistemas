# ADR 0007 — Saída monetária no JSON

Data: 29/11/2026. Status: **Aceito** pelo responsável em 29/11/2026 (resposta 1 do PR #32).
Substitui a parte de **saída** do [ADR 0005](0005-representacao-monetaria.md). Continuam valendo do ADR 0005: centavos inteiros em domínio, serviços e banco; entrada em reais com até duas casas; conversão só na fronteira da API.
Requisitos: D-4e, RN01, RN03, RN05, RN06, RN10, RN12, ENG-API. Issues: #18; vale para todas as rotas que devolvem dinheiro (#5 a #17).

## Contexto
O ADR 0005 decidiu que a saída tem sempre duas casas (`4.50`, como nos exemplos do PDF), com centavos convertidos em `Decimal` e uma classe de resposta própria escrevendo o número. O design da #18 (28/11) mostrou que isso não funciona sozinho: quando uma rota devolve um modelo, o FastAPI o serializa em modo JSON **antes** de chamar a classe de resposta, e nesse modo o Pydantic transforma `Decimal("4.50")` no texto `"4.50"`, entre aspas. Para manter `Decimal`, cada rota teria de chamar um auxiliar próprio em vez de devolver o modelo.

## Decisão
- **Tipo `Reais`** (`api/money.py`): dentro da aplicação é `int` em centavos; ao serializar para JSON vira `float` igual a `centavos / 100`.
- **`MoneyJSONResponse`** (`api/responses.py`), classe de resposta padrão da aplicação (`FastAPI(default_response_class=...)`): escreve todo `float` com exatamente duas casas (`f"{valor:.2f}"`) e o resto como a `JSONResponse` do Starlette (UTF-8, sem `NaN`). Um só ponto de formatação.
- **Rotas comuns.** Rotas usam o FastAPI normal (`response_model`, devolver o modelo). Nenhum auxiliar por rota.
- **Na API, `float` só para dinheiro.** Quantidades, tempos, contadores e identificadores são inteiros no PDF. `test_openapi_numbers_are_money` falha se algum `type: number` do OpenAPI não tiver `multipleOf: 0.01`.
- **Teste no corpo bruto.** Toda rota que devolve dinheiro tem um teste que confere o texto bruto da resposta (ex.: `"preco":6.50`, sem aspas). Na #18, uma rota de teste com `response_model` (`test_money_rendered_with_two_decimals`); da #5 em diante, um teste por rota, na issue da rota.
- **Limite de valor.** `f"{c / 100:.2f}"` reproduz exatamente os centavos `c`: verificado em 28/11 para todo `c` de 0 a 2.000.000 e para 200.000 valores aleatórios abaixo de 10¹⁴. A entrada recusa valores a partir de 10¹⁴ centavos (R$ 1 trilhão) com 400, e o serializador recusa os mesmos valores (um caso impossível no domínio, que viraria 500 `ERRO_INTERNO` em vez de um número errado).

## Consequências
- `float` aparece só como transporte na fronteira, para formatar; nenhuma conta de dinheiro usa `float`. Domínio, serviços e banco continuam em centavos (ADR 0005).
- Um campo `float` que não seja dinheiro quebra `test_openapi_numbers_are_money`: deve virar `int` ou `Reais`.
- A resposta é escrita por uma função própria, sem dependência nova.

## Limitação conhecida (entrada)
O FastAPI lê o corpo com `json.loads`, que converte números em `float` antes da validação. Um literal com mais de 15 algarismos significativos é arredondado antes de chegar ao validador: `4.999999999999999999` chega como `5.0` e é aceito como R$ 5,00. Para valores de crédito e preço reais a conversão é exata. Decidido em 29/11/2026: **fora do escopo**; não trocar o parser JSON do FastAPI. Registrado aqui porque o ADR 0005, aceito, não é reescrito.

## Alternativas consideradas
| Alternativa | Benefícios | Custos no contexto | Motivo da rejeição |
|---|---|---|---|
| A — `Decimal` e auxiliar `json_response(modelo)` em cada rota | Segue o texto do ADR 0005 | Se uma rota devolver o modelo direto, o JSON sai com `"4.50"` entre aspas; só o teste de corpo bruto de cada rota pegaria o erro | Rejeitada em 29/11/2026: o risco fica espalhado por todas as rotas |
| Texto `"4.50"` | Exato sem código próprio | Os exemplos do PDF usam números | Já rejeitada no ADR 0005 |
| Parser e codificador JSON próprios no lugar dos do FastAPI | Resolveria também a limitação da entrada | Mexe no núcleo do framework no prazo de 09/12 | Rejeitada em 29/11/2026 (fora do escopo) |

## Nota de implementação (29/11/2026)
No código, a decisão usa dois tipos em `api/money.py`: `ReaisEntrada` (entrada, ADR 0005) e `ReaisSaida` (saída, este ADR). Um tipo só faria o validador de entrada interpretar centavos de um modelo de resposta como reais. A decisão não muda. Detalhes no design da #18.

## Referências
- [Pydantic: serializadores](https://docs.pydantic.dev/latest/concepts/serialization/)
- [FastAPI: classe de resposta padrão](https://fastapi.tiangolo.com/advanced/custom-response/)
- [Python: especificação de formato](https://docs.python.org/3.12/library/string.html#format-specification-mini-language)
