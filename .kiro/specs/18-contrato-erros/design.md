# Design — #18 Padronizar validação e erros da API

Requisitos: [requirements.md](requirements.md). Status: **aprovado** em 29/11/2026 (rascunho de 28/11) e **implementado** em 29/11 no PR #32. Respostas do responsável e desvios da implementação no fim do arquivo.

## Visão geral
Três peças, cada uma na sua camada:
- `domain/errors.py`: exceções de domínio, sem HTTP;
- `api/errors.py`: o único mapeamento exceção → HTTP, os handlers, a tradução da validação e o auxiliar de OpenAPI;
- `api/money.py` e `api/responses.py`: conversão de reais para centavos na entrada e escrita com duas casas na saída ([ADR 0007](../../../docs/adr/0007-saida-monetaria.md)).

`create_app` registra tudo. Nenhuma rota do PDF é criada.

## Arquivos
```text
src/maquina_cafe/domain/errors.py     DomainError e subclasses
src/maquina_cafe/domain/money.py      format_brl(centavos) -> "R$ 3,50" (mensagens)
src/maquina_cafe/api/errors.py        Erro, DetalheErro, Motivo, ERROR_MAP, register_error_handlers, error_responses
src/maquina_cafe/api/money.py         tipo Reais (entrada e saída)
src/maquina_cafe/api/responses.py     MoneyJSONResponse
src/maquina_cafe/api/openapi.py       remove o 422 padrão do FastAPI e põe o 400
src/maquina_cafe/api/app.py           registra handlers, resposta padrão e OpenAPI
tests/unit/test_domain_errors.py
tests/unit/test_money.py
tests/integration/test_error_contract.py
tests/integration/test_money_api.py
tests/integration/test_openapi_errors.py
```

## Exceções de domínio
```python
class DomainError(Exception):
    """Base. Nome técnico em inglês; subclasses com nomes do domínio."""

    mensagem_padrao: ClassVar[str]

    def __init__(self, mensagem: str | None = None) -> None: ...
    @property
    def mensagem(self) -> str: ...
```

Nomes decididos em 28/11/2026 (sete primeiros) e 29/11/2026 (cinco últimos).

| Classe | `erro` | HTTP | Mensagem padrão |
|---|---|---|---|
| `LimiteCreditoExcedidoError` | `LIMITE_CREDITO_EXCEDIDO` | 400 | "O crédito não pode passar de R$ 50,00." |
| `SaldoInsuficienteError` | `CREDITO_INSUFICIENTE` | 402 | construída com saldo e preço: "Crédito de R$ 3,50 não cobre o preço de R$ 7,00." (exemplo 6 do PDF) |
| `EstoqueInsuficienteError` | `ESTOQUE_INSUFICIENTE` | 409 | "Estoque insuficiente para preparar a bebida." |
| `MaquinaOcupadaError` | `MAQUINA_OCUPADA` | 409 | "A máquina está preparando outra bebida." (exemplo 4 do PDF) |
| `EstadoInvalidoError` | `ESTADO_INVALIDO` | 409 | "Operação não permitida no estado atual da máquina." |
| `PedidoNaoCancelavelError` | `PEDIDO_NAO_CANCELAVEL` | 409 | "Só é possível cancelar pedidos em preparo." |
| `CapacidadeExcedidaError` | `CAPACIDADE_EXCEDIDA` | 422 | "A reposição ultrapassa a capacidade do reservatório." |
| `ProdutoNaoEncontradoError` | `PRODUTO_NAO_ENCONTRADO` | 404 | "Bebida não encontrada." |
| `PedidoNaoEncontradoError` | `PEDIDO_NAO_ENCONTRADO` | 404 | "Pedido não encontrado." |
| `DadosInvalidosError` | `DADOS_INVALIDOS` | 400 | "Dados inválidos." Para regras de domínio sobre valores (denominação de crédito, RN01; preço ≤ 0, RN10); sem `detalhes` |
| `MaquinaEmManutencaoError` | `MAQUINA_EM_MANUTENCAO` | 503 | "A máquina está em manutenção." |
| `LimpezaPendenteError` | `LIMPEZA_PENDENTE` | 503 | "A máquina aguarda limpeza." |

- O nome `SaldoInsuficienteError` foi decidido; o código continua `CREDITO_INSUFICIENTE`, como no exemplo 6 do PDF e no ADR 0003.
- As mensagens sem fonte no PDF são as padrão; cada issue de rota pode passar uma mais específica.
- Autenticação (`NAO_AUTORIZADO`, `CREDENCIAIS_INVALIDAS`): exceções técnicas em inglês, definidas na #12, registradas no mesmo `ERROR_MAP`.
- `domain/money.py` tem `format_brl(centavos: int) -> str` (`350` → `"R$ 3,50"`, `123456` → `"R$ 1.234,56"`) para as mensagens.

## Mapeamento e handlers (`api/errors.py`)
```python
class Motivo(StrEnum): ...      # lista fechada, tabela abaixo


class DetalheErro(BaseModel):
    campo: str
    motivo: Motivo


class Erro(BaseModel):          # nome igual ao schema de docs/api/openapi.yaml
    erro: str
    mensagem: str
    detalhes: list[DetalheErro] | None = None


ERROR_MAP: Mapping[type[DomainError], tuple[int, str]] = {
    SaldoInsuficienteError: (402, "CREDITO_INSUFICIENTE"),
    ...,
}


def register_error_handlers(app: FastAPI) -> None: ...
def error_responses(*codigos: str) -> dict[int, dict]: ...
```

| Origem | HTTP | `erro` | Fonte |
|---|---|---|---|
| `DomainError` (por classe, `ERROR_MAP`) | conforme tabela | conforme tabela | ADR 0003 |
| `RequestValidationError` | 400 | `DADOS_INVALIDOS`, com `detalhes` | ADR 0003 e adendo |
| Rota inexistente (`HTTPException` 404 do Starlette) | 404 | `NAO_ENCONTRADO` | ADR 0003 |
| Método não permitido (`HTTPException` 405) | 405 | `METODO_NAO_PERMITIDO`; mantém `Allow` | adendo de 29/11 |
| Qualquer outra exceção | 500 | `ERRO_INTERNO`; "Erro interno. Tente novamente."; sem `detalhes` | adendo de 29/11 |

- A busca usa a classe exata e, se não achar, a primeira classe mapeada na MRO. `test_every_domain_error_is_mapped` percorre todas as subclasses concretas de `DomainError` e exige uma entrada em `ERROR_MAP`.
- **500.** O handler de `Exception` chama `logger.exception("Erro não previsto em %s %s", metodo, caminho)` no logger `maquina_cafe.api` e devolve o envelope fixo. O Starlette ainda propaga a exceção depois de enviar a resposta, para o servidor registrá-la; a resposta já enviada não muda. Os testes usam `TestClient(app, raise_server_exceptions=False)`.

## Validação
`detalhes` vem de `exc.errors()`, um item por erro do Pydantic.

**`campo`:** o `loc` sem o primeiro elemento quando ele é `body`, `query`, `path`, `header` ou `cookie`; os demais elementos unidos por ponto (`("body", "itens", 0, "qtd")` → `"itens.0.qtd"`). Vira `"corpo"` quando não sobra nada (corpo ausente) e quando o erro é `json_invalid` (o `loc` traz a posição do erro no texto, não um campo).

**`motivo`:** lista fechada, publicada como `enum` no OpenAPI. Os validadores do projeto lançam `PydanticCustomError` com o próprio código como tipo (ex.: `PydanticCustomError("CASAS_DECIMAIS", ...)`), que vira o motivo diretamente. Os tipos do Pydantic são traduzidos pela tabela; tipo desconhecido vira `VALOR_INVALIDO`.

| `motivo` | Origem | Texto usado na `mensagem` |
|---|---|---|
| `CAMPO_OBRIGATORIO` | `missing` | "é obrigatório" |
| `JSON_INVALIDO` | `json_invalid` (campo `corpo`) | "não é um JSON válido" |
| `TIPO_INVALIDO` | `*_type` e `*_parsing` (`int_type`, `int_parsing`, `int_from_float`, `float_type`, `bool_type`, `string_type`, `dict_type`, `model_type`, `list_type` e afins); dinheiro booleano, texto ou nulo | "tem tipo inválido" |
| `ABAIXO_DO_MINIMO` | `greater_than`, `greater_than_equal`; dinheiro negativo | "está abaixo do mínimo permitido" |
| `ACIMA_DO_MAXIMO` | `less_than`, `less_than_equal`; dinheiro a partir de 10¹⁴ centavos | "está acima do máximo permitido" |
| `CASAS_DECIMAIS` | dinheiro com mais de duas casas | "tem mais de duas casas decimais" |
| `VALOR_NAO_FINITO` | dinheiro `NaN` ou infinito | "não é um número finito" |
| `FORMATO_INVALIDO` | reservado para validadores de formato do projeto (data e hora do relatório, #17) | "tem formato inválido" |
| `VALOR_INVALIDO` | qualquer outro tipo de erro | "é inválido" |

**`mensagem` do envelope:** com um item, `"Dados inválidos: '{campo}' {texto}."` (ex.: "Dados inválidos: 'valor' tem mais de duas casas decimais."); com vários, `"Dados inválidos: {n} problemas encontrados."`. Determinística, para os testes poderem comparar.

Exemplo:
```json
{"erro": "DADOS_INVALIDOS",
 "mensagem": "Dados inválidos: 'acucar' está acima do máximo permitido.",
 "detalhes": [{"campo": "acucar", "motivo": "ACIMA_DO_MAXIMO"}]}
```

## Dinheiro na entrada (`api/money.py`)
```python
Reais = Annotated[
    int,  # a aplicação recebe centavos
    BeforeValidator(cents_from_reais),
    PlainSerializer(reais_from_cents, return_type=float, when_used="json"),
    WithJsonSchema(
        {
            "type": "number",
            "multipleOf": 0.01,
            "minimum": 0,
            "description": "Valor em reais com duas casas decimais (ADR 0005 e 0007).",
            "examples": [4.5],
        }
    ),
]
```
`cents_from_reais(value)`, cada falha com `PydanticCustomError` e o motivo:
1. `bool`, texto, `None` ou qualquer tipo que não seja `int` ou `float` → `TIPO_INVALIDO` (em Python, `True` é `int`, por isso o teste explícito de `bool`).
2. `NaN` ou infinito → `VALOR_NAO_FINITO` (o `json.loads` usado pelo FastAPI aceita esses literais).
3. Converte com `Decimal(str(value))`: para `float`, `str` dá a menor representação que volta ao mesmo número (`10.50` → `Decimal("10.5")`; `10.505` → `Decimal("10.505")`).
4. Negativo → `ABAIXO_DO_MINIMO`; expoente menor que −2 → `CASAS_DECIMAIS`; a partir de 10¹⁴ centavos → `ACIMA_DO_MAXIMO`.
5. Devolve `int(d * 100)`, exato porque `d` tem no máximo duas casas.

**Limitação conhecida, fora do escopo (decisão de 29/11):** o parser JSON converte números em `float` antes da validação; `4.999999999999999999` chega como `5.0` e é aceito como R$ 5,00. Registrada no ADR 0007.

## Saída monetária (`api/responses.py`, ADR 0007)
Opção B, aprovada em 29/11/2026.
- `reais_from_cents(c)` devolve `c / 100` e lança `ValueError` se `c` for negativo ou a partir de 10¹⁴ (caso impossível, que vira 500 em vez de um número errado).
- `MoneyJSONResponse(JSONResponse).render(content)` percorre o conteúdo: `dict` e `list` recursivamente; `float` vira `f"{v:.2f}"` (recusa `NaN` e infinito); os demais valores usam `json.dumps(v, ensure_ascii=False)`; separadores compactos, como a `JSONResponse` do Starlette; codifica em UTF-8.
- `create_app` usa `FastAPI(default_response_class=MoneyJSONResponse)` e os handlers de erro devolvem a mesma classe.
- Rotas usam `response_model` normalmente; nenhum auxiliar por rota.

## OpenAPI (`api/openapi.py`)
`create_app` troca `app.openapi` por uma função que chama `fastapi.openapi.utils.get_openapi`, e depois:
- remove de cada operação a resposta 422 cujo schema aponta para `HTTPValidationError` (a padrão do FastAPI). Um 422 declarado pela rota usa o schema `Erro` e fica;
- acrescenta 400 com o schema `Erro` às operações com parâmetros ou corpo, se a rota ainda não o declarou;
- remove os schemas `HTTPValidationError` e `ValidationError` se ninguém mais os usa.

`error_responses("CREDITO_INSUFICIENTE", "MAQUINA_OCUPADA")` devolve o dicionário para o parâmetro `responses=` da rota, agrupado por status, com o schema `Erro` e um exemplo por código (`{"erro": ..., "mensagem": <mensagem padrão>}`).

## Testes
Rotas de teste montadas sobre `create_app(settings)` só nos testes, com `app.add_api_route`.

| Teste | Tipo | Verifica | Requisito |
|---|---|---|---|
| `test_default_messages` | unitário | mensagem padrão de cada exceção; mensagem personalizada substitui a padrão | 3.2 |
| `test_saldo_insuficiente_message_matches_pdf` | unitário | `SaldoInsuficienteError(saldo_centavos=350, preco_centavos=700)` → "Crédito de R$ 3,50 não cobre o preço de R$ 7,00." | 3.2 |
| `test_format_brl` | unitário | 0, 5, 50, 350, 5000, 123456 | 3.2 |
| `test_cents_from_reais_*` | unitário | aceitos: 0, 0.5, 10, 10.5, 10.50, 49.99, 50.00, 999999999999.99; rejeitados, com o motivo: 10.505, −1, −0.01, `true`, `"10.00"`, `None`, NaN, infinito, 10¹² | 5.1, 5.2 |
| `test_reais_from_cents_*` | unitário | 0, 350, 450, 5000; recusa −1 e 10¹⁴ | 5.3 |
| `test_encode_json_writes_floats_with_two_decimals_everywhere`, `test_money_response_render_is_utf8_json`, `test_encode_json_rejects_non_finite_floats` | unitário | `float` com duas casas em qualquer nível; texto com acento sem escape; `NaN` recusado | 5.3 |
| `test_error_contract` | integração | parametrizado por `ERROR_MAP`: status, corpo exato do envelope, `Content-Type` | 1.1, 4.1, 4.3 |
| `test_every_domain_error_is_mapped` | unitário | toda subclasse concreta de `DomainError` está no `ERROR_MAP` | 4.2 |
| `test_validation_errors_return_400` | integração | campo ausente, tipo errado, JSON malformado, corpo ausente, caminho não inteiro, consulta ausente, limites de inteiro → 400 com `detalhes` exatos (`campo`, `motivo`) e `mensagem` exata; nunca 422 | 2.1–2.3 |
| `test_validation_detalhes_structure` | integração | cada item tem só `campo` e `motivo`; `motivo` no `enum` | 2.2, 6.2 |
| `test_rejected_request_does_not_call_service` | integração | rota com dependência que conta chamadas: contador continua 0 após 400 | 2.4 |
| `test_framework_errors_use_envelope` | integração | 404 de rota; 405 com `Allow` | 1.2 |
| `test_internal_error_hides_details_and_logs` | integração | rota que lança `RuntimeError("segredo SELECT * FROM maquina")`: 500, corpo exatamente igual ao envelope fixo, sem "segredo", "RuntimeError" ou "Traceback"; `caplog` contém tipo, mensagem e rastreamento | 1.3 |
| `test_money_api_input_accepted`, `test_money_api_input_rejected` | integração | limites de `cents_from_reais` via HTTP, com `campo` e `motivo`; inclui o corpo bruto `{"valor": NaN}` | 5.1, 5.2 |
| `test_money_rendered_with_two_decimals` | integração | rota comum com `response_model` devolve 450, 0 e 1700 centavos; o texto bruto contém `4.50`, `0.00` e `17.00`, sem aspas | 5.3 |
| `test_openapi_error_contract` | integração | sem `HTTPValidationError`; 400 aponta para `Erro`; `motivo` com `enum`; 422 declarado mantido; exemplos de `error_responses`; dinheiro com `multipleOf: 0.01` | 5.5, 6.1–6.4 |
| `test_openapi_numbers_are_money` | integração | todo `type: number` do OpenAPI tem `multipleOf: 0.01` | 5.4 |

Cobertura esperada: 100% de linhas e ramos do código desta issue.

## Riscos
| Risco | Mitigação |
|---|---|
| Ambiente do agente não instala FastAPI nem Pydantic | CI do PR; nada é declarado como testado antes do run verde |
| Mudança interna do FastAPI no OpenAPI ou na serialização | Versões fixadas (ADR 0006); os testes de OpenAPI e de corpo bruto falham se o comportamento mudar |
| Tipos de erro novos do Pydantic | Caem em `VALOR_INVALIDO`; um teste com o tipo desconhecido garante o comportamento |
| Um `float` que não seja dinheiro entrar numa resposta | `test_openapi_numbers_are_money` |

## Respostas do responsável (29/11/2026)
1. Saída monetária: opção B. ADR 0007 escrito; ADR 0005 com ponteiro; teste de corpo bruto obrigatório.
2. `METODO_NAO_PERMITIDO` (405) e `ERRO_INTERNO` (500): aprovados, adendo ao ADR 0003. O 500 não expõe rastreamento nem detalhes internos; os detalhes vão para o log.
3. Nomes `ProdutoNaoEncontradoError`, `PedidoNaoEncontradoError`, `DadosInvalidosError`, `MaquinaEmManutencaoError`, `LimpezaPendenteError`: aprovados. Exceções de autenticação ficam na #12.
4. Validação: envelope do ADR 0003; `detalhes` como lista de `{campo, motivo}`, estruturada, sem texto livre.

Interpretações do agente nesta revisão, **aprovadas pelo responsável em 29/11/2026** e aplicadas no código:
- "Sem texto livre em `detalhes`" foi lido como: `motivo` é um código de lista fechada, não uma frase. A frase para pessoas fica só em `mensagem`.
- Com vários problemas, a `mensagem` diz "{n} problemas encontrados" em vez de "{n} campos", porque o Pydantic pode gerar mais de um erro para o mesmo campo.
- Teto da entrada em 10¹⁴ centavos (antes: 2⁶³ − 1), para que toda saída caiba no limite verificado do ADR 0007.
- `FORMATO_INVALIDO` entra na lista agora porque o contrato parcial do relatório (#17) já o usa no exemplo de data sem hora.

## Desvios da implementação (29/11/2026)
Verificados na CI (run [46300398169](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46300398169)).
1. **Dois tipos de dinheiro em vez de um `Reais`.** `ReaisEntrada` (entrada: reais → centavos) e `ReaisSaida` (saída: centavos → reais com duas casas, `int` estrito). Com um tipo só, o validador de entrada rodaria também ao montar um modelo de resposta: `Preco(preco=450)` com 450 centavos viraria R$ 450,00. A saída continua como no ADR 0007.
2. **`ERRO_HTTP` (aprovado pelo responsável em 01/12/2026).** Registrar um tradutor para `HTTPException` substitui o do FastAPI para todos os status. 404 e 405 usam os códigos aprovados; qualquer outro status lançado pelo framework mantém status e cabeçalhos e usa `erro: "ERRO_HTTP"`, mensagem "Não foi possível atender à requisição.". Nenhuma rota do projeto lança `HTTPException` (os serviços usam exceções de domínio). Teste: `test_other_http_errors_keep_status_and_headers`.
3. **`mensagem` é atributo, não propriedade**, em `DomainError`. Mesmo uso; menos código.
4. **Exceção de domínio sem mapeamento vira 500 `ERRO_INTERNO`** e é registrada no log, em vez de ficar sem tratamento. Só acontece se alguém lançar `DomainError` diretamente; `test_every_domain_error_is_mapped` impede subclasses sem mapeamento.
5. **Verificado no código do FastAPI 0.165.0:** com `default_response_class` definida na aplicação, o FastAPI não usa o caminho rápido que serializa direto em bytes (`dump_json`) e chama `MoneyJSONResponse`; ele valida o objeto devolvido sem convertê-lo antes em dicionário. `test_money_rendered_with_two_decimals` falha se isso mudar.
