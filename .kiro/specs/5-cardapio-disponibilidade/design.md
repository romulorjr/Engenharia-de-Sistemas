# Design — [P05] Implementar cardápio e disponibilidade (#5)

Requisitos: [requirements.md](requirements.md). Status: **aprovada** (PR #42, 30/11/2026). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md).

## Visão geral
```mermaid
flowchart LR
  Route["api/routes/products.py: GET /produtos"] --> Service["services/catalog.py: CardapioService.listar"]
  Service -->|uow.precos, uow.estoque| Uow["UnitOfWork (C-03)"]
  Service --> Domain["domain/catalog.py: CARDAPIO, disponivel"]
  Uow --> Repo["persistence/prices.py: SqlAlchemyPrecoRepository"]
  Repo --> Tabela[("preco (migração 0002)")]
```
O cardápio não depende do estado da máquina, então `CardapioService` **não** chama `atualizar_preparo` (C-07). A leitura usa uma unidade de trabalho como as demais, para ver preço e estoque do mesmo instante.

## Contratos
- **Publica C-08**: `Receita`, `CARDAPIO`, `PORCAO_ACUCAR_G`, `MAX_PORCOES_ACUCAR`, `obter_receita`, `consumo`, `disponivel`, `PrecoRepository`, `uow.precos`, `CardapioService.listar`, `GET /produtos`.
- **Consome**: C-01 (`ItemEstoque`), C-02 (cadeia de migrações; esta issue usa a revisão reservada `0002`), C-03 (`UnitOfWork`, `UnitOfWorkFactory`, `get_unit_of_work_factory`, fixture `uow_factory`), C-04 (`ApiModel`, `ROUTERS`).

## Arquivos
```text
src/maquina_cafe/domain/catalog.py                         Receita, CARDAPIO, constantes e funções puras
src/maquina_cafe/services/catalog.py                       PrecoRepository (Protocol), ItemCardapio, CardapioService
src/maquina_cafe/services/unit_of_work.py                  + atributo precos: PrecoRepository no UnitOfWork
src/maquina_cafe/persistence/prices.py                     PrecoModel, SqlAlchemyPrecoRepository
src/maquina_cafe/persistence/unit_of_work.py               + self.precos no __enter__
src/maquina_cafe/persistence/migrations/versions/0002_price_table.py
src/maquina_cafe/api/routes/products.py                    ProdutoResponse, GET /produtos
src/maquina_cafe/api/routes/__init__.py                    + router em ROUTERS
tests/unit/test_catalog.py
tests/integration/test_prices.py
tests/integration/test_menu_api.py
```

## Interfaces públicas
```python
# domain/catalog.py
PORCAO_ACUCAR_G = 5
MAX_PORCOES_ACUCAR = 3


@dataclass(frozen=True)
class Receita:
    id: int
    nome: str
    ingredientes: Mapping[ItemEstoque, int]  # só os itens com quantidade > 0; sem açúcar nem copo
    tempo_preparo_s: int
    preco_pdf_centavos: int  # preço inicial do PDF; o preço vigente vem do banco


CARDAPIO: tuple[Receita, ...]  # ids 1..5, na ordem do PDF


def obter_receita(produto_id: int) -> Receita: ...  # ProdutoNaoEncontradoError
def consumo(receita: Receita, porcoes_acucar: int) -> dict[ItemEstoque, int]: ...
def disponivel(receita: Receita, estoque: Mapping[ItemEstoque, int]) -> bool: ...
```
- `consumo` devolve a receita + `ACUCAR: 5 × porcoes` (só se > 0) + `COPOS: 1`. Valida `0 <= porcoes <= 3` com `ValueError` (programação; a API já rejeita antes com 400).
- `disponivel(r, e)` é `all(e[item] >= q for item, q in consumo(r, 0).items())`.

```python
# services/catalog.py
class PrecoRepository(Protocol):
    # get: centavos; ProdutoNaoEncontradoError se não houver linha
    def get(self, produto_id: int) -> int: ...
    def get_all(self) -> dict[int, int]: ...
    def set(self, produto_id: int, preco_centavos: int) -> None: ...  # usado pela [P16]


@dataclass(frozen=True)
class ItemCardapio:
    id: int
    nome: str
    preco_centavos: int
    tempo_preparo_s: int
    disponivel: bool


class CardapioService:
    def __init__(self, uow_factory: UnitOfWorkFactory) -> None: ...
    def listar(self) -> list[ItemCardapio]: ...
```

## Modelo de dados (migração `0002_price_table`, `down_revision = "0001"`)
```sql
CREATE TABLE preco (
  produto_id INTEGER PRIMARY KEY CHECK (produto_id BETWEEN 1 AND 5),
  preco_centavos INTEGER NOT NULL CHECK (preco_centavos > 0)
);
INSERT INTO preco VALUES (1, 400), (2, 450), (3, 600), (4, 650), (5, 700);
```
- Restrições `ck_preco_produto` e `ck_preco_positivo` (convenção de nomes da #4). `downgrade` remove a tabela.
- Valores escritos na migração (retrato do momento, como na `0001`); um teste compara com `CARDAPIO`.

## Contrato HTTP
`GET /produtos` → 200, `MoneyJSONResponse`:
```json
[
  {"id": 1, "nome": "Café expresso", "preco": 4.00, "tempoPreparoSegundos": 5, "disponivel": true},
  {"id": 2, "nome": "Café longo", "preco": 4.50, "tempoPreparoSegundos": 8, "disponivel": true},
  {"id": 3, "nome": "Café com leite", "preco": 6.00, "tempoPreparoSegundos": 10, "disponivel": true},
  {"id": 4, "nome": "Cappuccino", "preco": 6.50, "tempoPreparoSegundos": 12, "disponivel": true},
  {"id": 5, "nome": "Chocolate quente", "preco": 7.00, "tempoPreparoSegundos": 12, "disponivel": true}
]
```
- `ProdutoResponse(ApiModel)`: `id: int`, `nome: str`, `preco: ReaisSaida`, `tempo_preparo_segundos: int`, `disponivel: bool`. Os nomes em camelCase vêm do `ApiModel` (C-04).
- Sem erros próprios; erros genéricos (405, 500) pelo contrato da #18. Descrição da rota copiada de `docs/api/openapi.yaml`.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_menu_recipes_match_pdf` | `tests/unit/test_catalog.py` | unitário | `CARDAPIO` tem 5 receitas com ids 1–5, nomes, ingredientes, tempos e preços do PDF, nessa ordem | 1.1 |
| `test_consumption_includes_sugar_and_cup` | `tests/unit/test_catalog.py` | unitário | `consumo(cappuccino, 2)` é água 40, café 8, leite 100, chocolate 5, açúcar 10, copos 1 (exemplo do PDF) | 1.2 |
| `test_consumption_rejects_sugar_outside_0_to_3` | `tests/unit/test_catalog.py` | unitário | `consumo` com −1 ou 4 porções lança `ValueError` | 1.2 |
| `test_get_recipe_unknown_id_raises` | `tests/unit/test_catalog.py` | unitário | `obter_receita(0)` e `obter_receita(6)` lançam `ProdutoNaoEncontradoError` | 1.3 |
| `test_availability_ingredient_boundaries` | `tests/unit/test_catalog.py` | unitário | para cada ingrediente de cada receita: quantidade exata → disponível; uma unidade a menos → indisponível | 3.1 |
| `test_availability_zero_cups_makes_all_unavailable` | `tests/unit/test_catalog.py` | unitário | com 0 copo e o resto cheio, as cinco bebidas ficam indisponíveis; com 1 copo, disponíveis | 3.1 |
| `test_availability_ignores_sugar_stock` | `tests/unit/test_catalog.py` | unitário | com açúcar 0 e o resto cheio, as cinco bebidas continuam disponíveis | 3.2 |
| `test_price_migration_seeds_pdf_prices` | `tests/integration/test_prices.py` | integração | depois de `initialize_database`, `preco` tem 400, 450, 600, 650, 700, igual a `preco_pdf_centavos` de `CARDAPIO` | 2.1 |
| `test_price_constraints` | `tests/integration/test_prices.py` | integração | SQL com preço 0, preço negativo ou id 6 gera `IntegrityError` | 2.2 |
| `test_price_migration_downgrade` | `tests/integration/test_prices.py` | integração | `downgrade 0001` remove `preco` e mantém `maquina` e `reservatorio`; `upgrade head` recria | 2.1 |
| `test_price_repository_roundtrip` | `tests/integration/test_prices.py` | integração | `set(4, 525)` numa unidade de trabalho; outra lê `get(4) == 525` e `get_all()` com 5 itens; `get(9)` lança `ProdutoNaoEncontradoError` | 2.3 |
| `test_menu_endpoint_lists_five_drinks` | `tests/integration/test_menu_api.py` | integração | `GET /produtos` → 200 com as 5 bebidas em ordem e o corpo bruto contém `"preco":4.00` e `"tempoPreparoSegundos":5` | 4.1 |
| `test_menu_shows_price_from_database` | `tests/integration/test_menu_api.py` | integração | depois de `uow.precos.set(4, 525)`, o cappuccino aparece com `"preco":5.25` | 4.2 |
| `test_menu_reflects_stock_changes` | `tests/integration/test_menu_api.py` | integração | com café 7 g, as quatro bebidas com café ficam indisponíveis e o chocolate quente continua disponível | 3.1 |
| `test_menu_availability_ignores_state_and_credit` | `tests/integration/test_menu_api.py` | integração | com a máquina em MANUTENCAO e crédito 0, a disponibilidade é a mesma da máquina PRONTA | 3.3 |
| `test_openapi_documents_menu` | `tests/integration/test_menu_api.py` | integração | `/openapi.json` tem `GET /produtos` com resposta 200 em lista de `ProdutoResponse` e a descrição de D-Q3 | 4.3 |

## Riscos
| Risco | Mitigação |
|---|---|
| [P04] parte 3 (C-03) ainda não mesclada | Código contra contrato (kickoff); os testes de integração da rota esperam a parte 3 |
| [P09] também acrescenta um atributo à unidade de trabalho | Conflito de uma linha em `services/unit_of_work.py` e `persistence/unit_of_work.py`; a [P09] depende da [P05] e atualiza depois |
| Preço alterado entre listar e pedir | Esperado: o pedido grava o preço cobrado ([P09]) |

## Desvios da implementação (30/11/2026)
1. **Duas partes:** domínio (PR #48) e banco + rota (este PR), para ficar abaixo de 400 linhas e permitir revisão em paralelo.
2. **`PrecoRepository` em `services/unit_of_work.py`**, junto das outras interfaces de repository: `UnitOfWork` declara `precos: PrecoRepository`, e com a interface em `services/catalog.py` os dois módulos se importariam. O contrato C-08 foi ajustado; nenhuma assinatura mudou.
3. **`PrecoModel` em `persistence/models.py`**, para `Base.metadata` (alvo do Alembic) ter todas as tabelas; `persistence/prices.py` só tem o repository.
4. **`get_all` lança `MissingSeedError`** se faltar o preço de alguma das cinco bebidas, como os repositories da #4.
5. **Teste novo** `test_price_repository_reports_missing_seed`; `test_concurrent_initialization` (#4) passa a comparar com a revisão head, para não mudar a cada migração.
