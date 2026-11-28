# Design — #18 Padronizar validação e erros da API

Requisitos: [requirements.md](requirements.md). Status: **rascunho para revisão**, 28/11/2026.

## Visão geral
Três peças, cada uma na sua camada:
- `domain/errors.py`: exceções de domínio, sem HTTP;
- `api/errors.py`: o único mapeamento exceção → HTTP, os handlers e o auxiliar de OpenAPI;
- `api/money.py` e `api/responses.py`: conversão de reais para centavos na entrada e escrita com duas casas na saída.

`create_app` registra tudo. Nenhuma rota do PDF é criada.

## Arquivos
```text
src/maquina_cafe/domain/errors.py     DomainError e subclasses
src/maquina_cafe/domain/money.py      format_brl(centavos) -> "R$ 3,50" (mensagens)
src/maquina_cafe/api/errors.py        Erro (schema), ERROR_MAP, register_error_handlers, error_responses
src/maquina_cafe/api/money.py         tipo Reais (entrada e saída)
src/maquina_cafe/api/responses.py     MoneyJSONResponse (ver "Saída monetária")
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

| Classe | `erro` | HTTP | Nome | Mensagem padrão |
|---|---|---|---|---|
| `ProdutoNaoEncontradoError` | `PRODUTO_NAO_ENCONTRADO` | 404 | proposto | "Bebida não encontrada." |
| `PedidoNaoEncontradoError` | `PEDIDO_NAO_ENCONTRADO` | 404 | proposto | "Pedido não encontrado." |
| `DadosInvalidosError` | `DADOS_INVALIDOS` | 400 | proposto | "Dados inválidos." (usada por regras de domínio sobre valores: denominação de crédito, RN01; preço ≤ 0, RN10) |
| `LimiteCreditoExcedidoError` | `LIMITE_CREDITO_EXCEDIDO` | 400 | decidido | "O crédito não pode passar de R$ 50,00." |
| `SaldoInsuficienteError` | `CREDITO_INSUFICIENTE` | 402 | decidido | construída com saldo e preço: "Crédito de R$ 3,50 não cobre o preço de R$ 7,00." (exemplo 6 do PDF) |
| `EstoqueInsuficienteError` | `ESTOQUE_INSUFICIENTE` | 409 | decidido | "Estoque insuficiente para preparar a bebida." |
| `MaquinaOcupadaError` | `MAQUINA_OCUPADA` | 409 | decidido | "A máquina está preparando outra bebida." (exemplo 4 do PDF) |
| `EstadoInvalidoError` | `ESTADO_INVALIDO` | 409 | decidido | "Operação não permitida no estado atual da máquina." |
| `PedidoNaoCancelavelError` | `PEDIDO_NAO_CANCELAVEL` | 409 | decidido | "Só é possível cancelar pedidos em preparo." |
| `CapacidadeExcedidaError` | `CAPACIDADE_EXCEDIDA` | 422 | decidido | "A reposição ultrapassa a capacidade do reservatório." |
| `MaquinaEmManutencaoError` | `MAQUINA_EM_MANUTENCAO` | 503 | proposto | "A máquina está em manutenção." |
| `LimpezaPendenteError` | `LIMPEZA_PENDENTE` | 503 | proposto | "A máquina aguarda limpeza." |

- O nome `SaldoInsuficienteError` foi decidido; o código continua `CREDITO_INSUFICIENTE`, como no exemplo 6 do PDF e no ADR 0003.
- As mensagens padrão marcadas sem fonte são propostas; cada issue de rota pode passar uma mensagem mais específica.
- Autenticação (`NAO_AUTORIZADO`, `CREDENCIAIS_INVALIDAS`) fica na #12. Proposta: exceções técnicas em inglês (`InvalidTokenError`, `InvalidCredentialsError`) em `api/`, porque só a API conhece token; elas entram no mesmo `ERROR_MAP`.
- `domain/money.py` tem `format_brl(centavos: int) -> str` (`350` → `"R$ 3,50"`, `123456` → `"R$ 1.234,56"`) para as mensagens. Nome técnico em inglês.

## Mapeamento e handlers (`api/errors.py`)
```python
class Erro(BaseModel):          # nome igual ao schema de docs/api/openapi.yaml
    erro: str
    mensagem: str
    detalhes: list[DetalheErro] | None = None

ERROR_MAP: Mapping[type[DomainError], tuple[int, str]] = {
    SaldoInsuficienteError: (402, "CREDITO_INSUFICIENTE"), ...
}

def register_error_handlers(app: FastAPI) -> None: ...
def error_responses(*codigos: str) -> dict[int, dict]: ...
```

| Origem | HTTP | `erro` | Fonte |
|---|---|---|---|
| `DomainError` (por classe, `ERROR_MAP`) | conforme tabela | conforme tabela | ADR 0003 |
| `RequestValidationError` | 400 | `DADOS_INVALIDOS` | ADR 0003 |
| Rota inexistente (`HTTPException` 404 do Starlette) | 404 | `NAO_ENCONTRADO` | ADR 0003 |
| Método não permitido (`HTTPException` 405) | 405 | `METODO_NAO_PERMITIDO` | **proposto**; não está no ADR 0003. Mantém o cabeçalho `Allow` |
| Qualquer outra exceção | 500 | `ERRO_INTERNO` | **proposto**; mensagem fixa "Erro interno. Tente novamente."; exceção registrada com `logging.exception` |

- A busca usa a classe exata e, se não achar, a primeira classe mapeada na MRO. `test_every_domain_error_is_mapped` percorre todas as subclasses concretas de `DomainError` e exige uma entrada em `ERROR_MAP`.
- Os códigos propostos entram em um adendo ao ADR 0003 se aprovados. O adendo só acrescenta linhas; não muda decisão aceita.

**Validação.** `detalhes` vem de `exc.errors()`:
- `campo`: o `loc` sem a origem (`("body", "valor")` → `"valor"`; `("query", "from")` → `"from"`); JSON malformado vira `"corpo"`.
- `mensagem`: traduzida pelo tipo de erro do Pydantic. Proposta de tabela inicial: `missing` → "Campo obrigatório."; `json_invalid` → "JSON inválido."; `int_parsing`/`int_type` → "Deve ser um número inteiro."; `greater_than_equal` → "Deve ser maior ou igual a {ge}."; `less_than_equal` → "Deve ser menor ou igual a {le}."; `value_error` → a mensagem do nosso validador, sem o prefixo "Value error, "; demais → "Valor inválido.".
- `mensagem` do envelope: com um problema, `"Dados inválidos: {campo}: {mensagem}"`; com vários, `"Dados inválidos em {n} campos."`.

## Dinheiro na entrada (`api/money.py`)
```python
Reais = Annotated[
    int,  # a aplicação recebe centavos
    BeforeValidator(cents_from_reais),
    PlainSerializer(...),  # ver "Saída monetária"
    WithJsonSchema(
        {
            "type": "number",
            "multipleOf": 0.01,
            "minimum": 0,
            "description": "Valor em reais com duas casas decimais (ADR 0005).",
            "examples": [4.5],
        }
    ),
]
```
`cents_from_reais(value)`:
1. Rejeita `bool` (em Python, `True` é `int`) e qualquer tipo que não seja `int` ou `float`, inclusive texto como `"10.00"`.
2. Rejeita `NaN` e infinito (o `json.loads` usado pelo FastAPI aceita esses literais).
3. Converte com `Decimal(str(value))`. Para `float`, `str` dá a menor representação que volta ao mesmo número, então `10.50` vira `Decimal("10.5")` e `10.505` vira `Decimal("10.505")`.
4. Rejeita negativo e expoente menor que −2 (mais de duas casas).
5. Devolve `int(d * 100)`, exato porque `d` tem no máximo duas casas.
6. Rejeita valores acima do maior inteiro do SQLite (2⁶³ − 1 centavos), para não virar erro 500 no banco.

**Limitação conhecida.** O FastAPI converte o corpo com `json.loads`, que transforma números em `float` antes da validação. Um literal com mais de 15 algarismos significativos é arredondado antes de chegar ao validador: `4.999999999999999999` chega como `5.0` e é aceito como R$ 5,00. Testado localmente em 28/11. Para valores reais de crédito e preço, a conversão é exata. O ADR 0005 diz "sem passar por aritmética de ponto flutuante": não há aritmética em `float`, só a conversão do parser. Evitar até isso exigiria trocar o parser JSON do FastAPI, o que não compensa no prazo.

## Saída monetária (decisão necessária)
O ADR 0005 pede números com exatamente duas casas (`4.50`) e diz que uma classe de resposta própria escreve o número. O problema: quando uma rota devolve um modelo, o FastAPI o serializa em modo JSON **antes** de chamar a classe de resposta, e nesse modo o Pydantic transforma `Decimal("4.50")` em texto `"4.50"`. A classe de resposta sozinha não resolve.

| Opção | Como funciona | Benefícios | Custos |
|---|---|---|---|
| **B (recomendada)** | `Reais` serializa para `float` em modo JSON (`cents / 100`). `MoneyJSONResponse`, resposta padrão da aplicação, escreve todo `float` com duas casas. Um teste exige que todo `type: number` do OpenAPI tenha `multipleOf: 0.01`, ou seja, que todo `float` da API seja dinheiro (quantidades, tempos e contadores são inteiros no PDF) | Rotas usam o FastAPI normal (`response_model`, retorno do modelo); ninguém precisa lembrar de um auxiliar | Usa `float` como transporte da saída. Testado em 28/11: `f"{c / 100:.2f}"` reproduz exatamente os centavos para todo `c` de 0 a 2.000.000 e para 200.000 valores aleatórios abaixo de 10¹⁴. Exige um ADR 0007 que complementa o ADR 0005 nesse ponto |
| A | `Reais` serializa para `Decimal` em modo Python. Cada rota devolve `json_response(modelo)`, que usa `model_dump(mode="python")` e escreve `Decimal` como número | Segue o texto do ADR 0005 sem novo ADR | Toda rota precisa usar o auxiliar; se alguém devolver o modelo direto, o JSON sai com `"4.50"` entre aspas. Só os testes de texto bruto de cada rota pegam o erro |

`MoneyJSONResponse.render` percorre o conteúdo (dict, list, valores) e escreve cada valor com `json.dumps(..., ensure_ascii=False)`, exceto o tipo monetário (`float` na opção B, `Decimal` na A), que vira o número com duas casas. Sem dependência nova.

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
| `test_cents_from_reais_*` | unitário | aceitos: 0, 0.5, 10, 10.5, 10.50, 49.99, 50.00; rejeitados: 10.505, −1, −0.01, `true`, `"10.00"`, `None`, NaN, infinito, 2⁶³ centavos | 5.1, 5.2 |
| `test_error_contract` | integração | parametrizado por `ERROR_MAP`: status, corpo exato do envelope, `Content-Type` | 1.1, 4.1, 4.3 |
| `test_every_domain_error_is_mapped` | unitário | toda subclasse concreta de `DomainError` está no `ERROR_MAP` | 4.2 |
| `test_validation_errors_return_400` | integração | campo ausente, tipo errado, JSON malformado, parâmetro de caminho não inteiro, consulta ausente → 400 com `detalhes`; nunca 422 | 2.1, 2.2 |
| `test_rejected_request_does_not_call_service` | integração | rota com dependência que conta chamadas: contador continua 0 após 400 | 2.3 |
| `test_framework_errors_use_envelope` | integração | 404 de rota, 405 com `Allow`, 500 com `TestClient(raise_server_exceptions=False)` sem vazar a mensagem original | 1.2, 1.3 |
| `test_money_api_input` | integração | os mesmos limites de `cents_from_reais` via HTTP, incluindo o corpo bruto `{"valor": NaN}` | 5.1, 5.2 |
| `test_money_rendered_with_two_decimals` | integração | texto bruto contém `4.50`, `0.00`, `17.00` sem aspas | 5.3 |
| `test_openapi_error_contract` | integração | sem `HTTPValidationError`; 400 aponta para `Erro`; 422 declarado mantido; exemplos de `error_responses`; dinheiro com `multipleOf: 0.01` | 5.4, 6.1–6.3 |
| `test_openapi_numbers_are_money` | integração | só na opção B: todo `type: number` tem `multipleOf: 0.01` | 5.3 |

Cobertura esperada: 100% de linhas e ramos do código desta issue.

## Riscos
| Risco | Mitigação |
|---|---|
| Ambiente do agente não instala FastAPI nem Pydantic | CI do PR; nada é declarado como testado antes do run verde |
| Mudança interna do FastAPI no OpenAPI ou na serialização | Versões fixadas (ADR 0006); os testes de OpenAPI e de texto bruto falham se o comportamento mudar |
| Mensagens do Pydantic mudarem de tipo | A tradução usa o `type` do erro, não o texto; tipos desconhecidos caem em "Valor inválido." |

## Questões para o responsável
1. Saída monetária: opção B (recomendada, exige ADR 0007) ou A.
2. Códigos novos `METODO_NAO_PERMITIDO` (405) e `ERRO_INTERNO` (500), registrados como adendo ao ADR 0003.
3. Nomes propostos: `ProdutoNaoEncontradoError`, `PedidoNaoEncontradoError`, `DadosInvalidosError`, `MaquinaEmManutencaoError`, `LimpezaPendenteError`; e exceções de autenticação em inglês na #12.
4. Formato da `mensagem` de validação (primeiro problema por extenso; contagem quando houver vários).
