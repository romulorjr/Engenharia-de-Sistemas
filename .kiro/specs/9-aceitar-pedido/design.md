# Design — [P09] Aceitar pedido e debitar atomicamente (#9)

Requisitos: [requirements.md](requirements.md). Status: **aprovada** (PR #42, 30/11/2026). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md). Decisão de padrão: [ADR 0008](../../../docs/adr/0008-controle-de-estados.md) (proposto).

## Visão geral
```mermaid
flowchart LR
  Route["api/routes/orders.py: POST /pedidos"] --> Service["services/orders.py: PedidoService.criar"]
  Service --> Prep["services/preparation.py: atualizar_preparo (C-07)"]
  Service --> Accept["domain/order.py: aceitar_pedido"]
  Accept --> Guard["domain/guards.py: exigir_pronta (C-09)"]
  Accept --> Catalog["domain/catalog.py: consumo (C-08)"]
  Accept --> State["domain/state.py: transicionar"]
  Service -->|maquina, estoque, precos, pedidos| Uow["UnitOfWork (C-03)"]
  Uow --> Repo["persistence/orders.py: SqlAlchemyPedidoRepository"]
  Repo --> Tabela[("pedido (migração 0003)")]
```
`aceitar_pedido` é uma função pura: recebe máquina, estoque, receita, açúcar, preço e instante, e devolve a máquina, o estoque e o pedido novos, ou lança a exceção da primeira regra violada. O serviço só lê, chama e grava, tudo dentro de uma unidade de trabalho.

## Contratos
- **Publica C-10** (`EventoMaquina`, `TRANSICOES`, `transicionar`, `estado_apos_conclusao`) e **C-11** (`StatusPedido`, `Pedido`, `aceitar_pedido`, `AceitePedido`, `PedidoRepository`, `uow.pedidos`, migração `0003`, `PedidoService.criar`, `PedidoCriado`, `POST /pedidos`).
- **Consome**: C-01, C-02 (revisão reservada `0003`, depois da `0002` da [P05]), C-03, C-04, C-05, C-07, C-08, C-09, C-12 (`format_instant`).

## Arquivos
```text
src/maquina_cafe/domain/state.py                          EventoMaquina, TRANSICOES, transicionar, estado_apos_conclusao
src/maquina_cafe/domain/order.py                          StatusPedido, Pedido, AceitePedido, aceitar_pedido, instantes
src/maquina_cafe/services/orders.py                       PedidoRepository (Protocol), PedidoCriado, PedidoService
src/maquina_cafe/services/unit_of_work.py                 + atributo pedidos: PedidoRepository
src/maquina_cafe/persistence/orders.py                    PedidoModel, SqlAlchemyPedidoRepository
src/maquina_cafe/persistence/unit_of_work.py              + self.pedidos
src/maquina_cafe/persistence/migrations/versions/0003_order_table.py
src/maquina_cafe/api/routes/orders.py                     PedidoRequest, PedidoCriadoResponse, POST /pedidos
src/maquina_cafe/api/routes/__init__.py                   + router em ROUTERS
tests/unit/test_state.py
tests/unit/test_order.py
tests/integration/test_orders.py                          migração e repository
tests/integration/test_orders_api.py
```

## Interfaces públicas
```python
# domain/state.py (ADR 0008)
class EventoMaquina(StrEnum):
    PEDIDO_ACEITO = "PEDIDO_ACEITO"
    PREPARO_CONCLUIDO = "PREPARO_CONCLUIDO"
    PEDIDO_CANCELADO = "PEDIDO_CANCELADO"
    ENTRAR_MANUTENCAO = "ENTRAR_MANUTENCAO"
    SAIR_MANUTENCAO = "SAIR_MANUTENCAO"
    LIMPEZA_REGISTRADA = "LIMPEZA_REGISTRADA"


TRANSICOES: Mapping[tuple[EstadoMaquina, EventoMaquina], EstadoMaquina]  # tabela abaixo


def transicionar(
    estado: EstadoMaquina, evento: EventoMaquina, *, limpeza_pendente: bool = False
) -> EstadoMaquina:
    """Destino da tabela. Com limpeza_pendente, PREPARO_CONCLUIDO e SAIR_MANUTENCAO levam a
    AGUARDANDO_LIMPEZA. Par ausente: EstadoInvalidoError."""


def estado_apos_conclusao(maquina: Maquina) -> EstadoMaquina:
    """Estado depois de concluir um preparo; recebe a máquina com o contador já incrementado.
    Onda 2: sempre PRONTA. A [P15] passa limpeza_pendente(maquina) (#37)."""
```

| Estado | Evento | Destino | Com `limpeza_pendente=True` | Quem usa |
|---|---|---|---|---|
| PRONTA | PEDIDO_ACEITO | PREPARANDO | PREPARANDO | [P09] |
| PREPARANDO | PREPARO_CONCLUIDO | PRONTA | AGUARDANDO_LIMPEZA | [P10], [P15] |
| PREPARANDO | PEDIDO_CANCELADO | PRONTA | PRONTA | [P11] |
| PRONTA | ENTRAR_MANUTENCAO | MANUTENCAO | MANUTENCAO | [P13] |
| AGUARDANDO_LIMPEZA | ENTRAR_MANUTENCAO | MANUTENCAO | MANUTENCAO | [P13] |
| MANUTENCAO | SAIR_MANUTENCAO | PRONTA | AGUARDANDO_LIMPEZA | [P13] |
| MANUTENCAO | LIMPEZA_REGISTRADA | MANUTENCAO | MANUTENCAO | [P15] |

Os 17 pares restantes (4 estados × 6 eventos − 7) lançam `EstadoInvalidoError`. Os serviços do cliente chamam `exigir_pronta` antes, para devolver os códigos do cliente (409/503) em vez de `ESTADO_INVALIDO`.

```python
# domain/order.py
class StatusPedido(StrEnum):
    EM_PREPARO = "EM_PREPARO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"


@dataclass(frozen=True)
class Pedido:
    id: int | None  # None até ser gravado
    produto_id: int
    acucar: int
    preco_centavos: int  # preço cobrado (D-4b)
    status: StatusPedido
    criado_em: datetime  # UTC, com fuso, em segundos inteiros
    previsao_termino: datetime  # UTC, com fuso, em segundos inteiros
    concluido_em: datetime | None = None
    cancelado_em: datetime | None = None

    # concluir: CONCLUIDO, concluido_em = previsao_termino; só de EM_PREPARO
    def concluir(self) -> "Pedido": ...

    # cancelar: CANCELADO, cancelado_em = agora truncado; senão PedidoNaoCancelavelError
    def cancelar(self, agora: datetime) -> "Pedido": ...


@dataclass(frozen=True)
class AceitePedido:
    maquina: Maquina
    estoque: dict[ItemEstoque, int]
    pedido: Pedido


def aceitar_pedido(
    maquina: Maquina,
    estoque: Mapping[ItemEstoque, int],
    receita: Receita,
    porcoes_acucar: int,
    preco_centavos: int,
    agora: datetime,
) -> AceitePedido:
    """Ordem: exigir_pronta → crédito (SaldoInsuficienteError com saldo e preço) → estoque
    (EstoqueInsuficienteError). Máquina nova: crédito − preço, estado PREPARANDO."""


def truncar_no_segundo(instante: datetime) -> datetime: ...
def arredondar_para_cima_no_segundo(instante: datetime) -> datetime: ...
```
- `concluir` em pedido que não está EM_PREPARO lança `ValueError` (erro de programação: só `atualizar_preparo` chama, e só para o pedido em preparo).
- `aceitar_pedido` recebe `agora` com fuso; `criado_em = truncar_no_segundo(agora)`, `previsao_termino = arredondar_para_cima_no_segundo(agora + timedelta(seconds=receita.tempo_preparo_s))`.

```python
# services/orders.py
class PedidoRepository(Protocol):
    def add(self, pedido: Pedido) -> Pedido: ...  # devolve com id
    def get(self, pedido_id: int) -> Pedido | None: ...
    def get_em_preparo(self) -> Pedido | None: ...
    def save(self, pedido: Pedido) -> None: ...  # status e instantes de um pedido existente


@dataclass(frozen=True)
class PedidoCriado:
    pedido: Pedido
    produto: str
    credito_restante_centavos: int


class PedidoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def criar(self, produto_id: int, porcoes_acucar: int) -> PedidoCriado: ...
```
`criar`: `receita = obter_receita(produto_id)` (404 antes de tudo); depois, numa unidade de trabalho: `agora = clock.now()`, `maquina = atualizar_preparo(uow, agora)`, `preco = uow.precos.get(produto_id)`, `estoque = uow.estoque.get_all()`, `aceite = aceitar_pedido(...)`, `uow.maquina.save(aceite.maquina)`, `uow.estoque.set` só nos itens que mudaram, `pedido = uow.pedidos.add(aceite.pedido)`.

## Modelo de dados (migração `0003_order_table`, `down_revision = "0002"`)
```sql
CREATE TABLE pedido (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  produto_id INTEGER NOT NULL REFERENCES preco (produto_id),
  acucar INTEGER NOT NULL CHECK (acucar BETWEEN 0 AND 3),
  preco_centavos INTEGER NOT NULL CHECK (preco_centavos > 0),
  status TEXT NOT NULL CHECK (status IN ('EM_PREPARO', 'CONCLUIDO', 'CANCELADO')),
  criado_em DATETIME NOT NULL,
  previsao_termino DATETIME NOT NULL,
  concluido_em DATETIME,
  cancelado_em DATETIME,
  CHECK ((status = 'CONCLUIDO') = (concluido_em IS NOT NULL)),
  CHECK ((status = 'CANCELADO') = (cancelado_em IS NOT NULL))
);
CREATE UNIQUE INDEX ux_pedido_um_em_preparo ON pedido (status) WHERE status = 'EM_PREPARO';
```
- `AUTOINCREMENT` impede reaproveitar ids depois de um reinício.
- Instantes gravados em UTC sem fuso (`DateTime` do SQLAlchemy, texto no SQLite); o repository converte para `datetime` com `UTC` na leitura e recusa `datetime` sem fuso na escrita (`ValueError`).
- O índice parcial é a segunda barreira contra dois pedidos em preparo; a primeira é o `BEGIN IMMEDIATE` (ADR 0002). O teste com conexões independentes é a #36.
- `downgrade` remove índice e tabela. Restrições com nome (`ck_pedido_acucar`, `ck_pedido_preco`, `ck_pedido_status`, `ck_pedido_concluido_em`, `ck_pedido_cancelado_em`).

## Contrato HTTP
`POST /pedidos`, corpo `{"produtoId": 4, "acucar": 2}` (`PedidoRequest(ApiModel)`: `produto_id: StrictInt`, `acucar: StrictInt = Field(ge=0, le=3)`; os dois obrigatórios).

201, com o relógio em 30/11/2026 17:00:00 UTC e crédito R$ 10,00:
```json
{"id": 1, "produto": "Cappuccino", "acucar": 2, "status": "EM_PREPARO", "preco": 6.50,
 "creditoRestante": 3.50, "previsaoTermino": "2026-11-30T14:00:12-03:00"}
```

| Situação (na ordem da verificação) | HTTP | `erro` |
|---|---|---|
| `acucar` fora de 0–3, tipo errado, campo ausente, JSON malformado | 400 | `DADOS_INVALIDOS` com `detalhes` |
| `produtoId` sem bebida | 404 | `PRODUTO_NAO_ENCONTRADO` |
| Máquina PREPARANDO (preparo ainda não vencido) | 409 | `MAQUINA_OCUPADA` ("A máquina está preparando outra bebida.") |
| MANUTENCAO / AGUARDANDO_LIMPEZA | 503 | `MAQUINA_EM_MANUTENCAO` / `LIMPEZA_PENDENTE` |
| Crédito < preço | 402 | `CREDITO_INSUFICIENTE` ("Crédito de R$ 3,50 não cobre o preço de R$ 7,00.") |
| Falta ingrediente, açúcar ou copo | 409 | `ESTOQUE_INSUFICIENTE` |

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_transition_table` | `tests/unit/test_state.py` | unitário | os sete pares da tabela levam ao destino documentado, sem e com `limpeza_pendente` | 4.1, 4.3 |
| `test_invalid_transitions_raise` | `tests/unit/test_state.py` | unitário | os 17 pares fora da tabela lançam `EstadoInvalidoError` | 4.2 |
| `test_estado_apos_conclusao_requires_cleaning_at_30` | `tests/unit/test_state.py` | unitário | com contador 1, 29, 30 e 31, devolvia PRONTA na onda 2; a [P15] mudou o teste e o nome, e hoje 30 e 31 levam a AGUARDANDO_LIMPEZA | 4.3 |
| `test_accept_order_pdf_example` | `tests/unit/test_order.py` | unitário | cappuccino, 2 açúcares, crédito 1000, preço 650: crédito 350, estoque −40/−8/−100/−5/−10/−1, PREPARANDO, pedido EM_PREPARO com preço 650 | 2.1, 2.3 |
| `test_accept_order_check_order` | `tests/unit/test_order.py` | unitário | PREPARANDO sem crédito → `MaquinaOcupadaError`; PRONTA sem crédito e sem estoque → `SaldoInsuficienteError`; crédito ok sem estoque → `EstoqueInsuficienteError` | 1.6 |
| `test_accept_order_credit_boundary` | `tests/unit/test_order.py` | unitário | crédito igual ao preço é aceito e zera o saldo; 1 centavo a menos lança `SaldoInsuficienteError` com "Crédito de R$ 6,49 não cobre o preço de R$ 6,50." | 1.4 |
| `test_accept_order_stock_boundaries` | `tests/unit/test_order.py` | unitário | para cada item do consumo (com 3 açúcares = 15 g e 1 copo): quantidade exata → aceito; uma unidade a menos → `EstoqueInsuficienteError` | 1.5 |
| `test_order_times_are_whole_seconds` | `tests/unit/test_order.py` | unitário | agora 17:00:00.400 e 12 s → `criado_em` 17:00:00, `previsao_termino` 17:00:13; agora 17:00:00.000 → 17:00:12 | 3.2 |
| `test_pedido_concluir_and_cancelar` | `tests/unit/test_order.py` | unitário | `concluir` grava `concluido_em = previsao_termino`; `cancelar` de EM_PREPARO grava `cancelado_em`; `cancelar` de CONCLUIDO ou CANCELADO lança `PedidoNaoCancelavelError` | C-11 |
| `test_order_migration_constraints` | `tests/integration/test_orders.py` | integração | SQL com açúcar 4, preço 0, status inválido, produto 9, CONCLUIDO sem `concluido_em` ou um segundo EM_PREPARO gera `IntegrityError` | 2.5 |
| `test_order_migration_downgrade` | `tests/integration/test_orders.py` | integração | `downgrade 0002` remove `pedido` e mantém `preco`; `upgrade head` recria | C-02 |
| `test_order_repository_roundtrip` | `tests/integration/test_orders.py` | integração | `add` devolve id 1; `get`, `get_em_preparo` e `save` preservam campos e devolvem instantes em UTC com fuso; `datetime` sem fuso lança `ValueError` | 3.1 |
| `test_create_order_pdf_example` | `tests/integration/test_orders_api.py` | integração | crédito 10.00, `{"produtoId":4,"acucar":2}` → 201 com o corpo bruto do exemplo acima; banco com PREPARANDO, crédito 350 e estoque descontado | 2.1, 3.3, 5.1 |
| `test_create_order_validation_errors` | `tests/integration/test_orders_api.py` | integração | `acucar` 4, −1, `"2"`, ausente e `produtoId` ausente → 400 com o `motivo` esperado | 1.1 |
| `test_create_order_domain_errors` | `tests/integration/test_orders_api.py` | integração | 404, 409 `MAQUINA_OCUPADA`, 503 (dois códigos), 402 com a mensagem do PDF e 409 `ESTOQUE_INSUFICIENTE`; em todos, crédito, estoque, estado e `pedido` inalterados | 1.2–1.6 |
| `test_order_rollback_on_midway_failure` | `tests/integration/test_orders_api.py` | integração | com `uow.pedidos.add` falhando depois de gravar máquina e estoque (fábrica substituída em `dependency_overrides`), a resposta é 500 `ERRO_INTERNO` e nada muda no banco | 2.2 |
| `test_order_keeps_charged_price` | `tests/integration/test_orders_api.py` | integração | depois do pedido, `uow.precos.set(4, 900)` não muda `preco_centavos` do pedido gravado | 2.4 |
| `test_openapi_documents_create_order` | `tests/integration/test_orders_api.py` | integração | `/openapi.json` tem `POST /pedidos` com 201 e erros 400, 402, 404, 409 e 503 | 5.2 |

## Riscos
| Risco | Mitigação |
|---|---|
| Depende de [P05] (preço, `0002`), [P07] (guarda, esboço de C-07) e [P12] parte 2 (C-12) | Código contra contrato; ordem de merge [P05] → [P07] → [P09] |
| Dois PRs acrescentando atributos à unidade de trabalho ([P05], [P09]) | A [P09] atualiza a branch depois da [P05]; conflito de uma linha |
| A tabela de estados não cobre um caso do PDF | ADR 0008 lista as sete transições a partir das regras RN04, RN05, RN07, RN08; revisão da [P10], [P11] e [P13] confere |

## Desvios da implementação (30/11/2026)
1. **Quatro partes** (limite de 400 linhas): transições (PR #50), domínio do pedido, migração e repository, serviço e rota.
2. **`PedidoRepository` em `services/unit_of_work.py`**, junto das outras interfaces (como `PrecoRepository`, [P05]); contrato C-11 ajustado sem mudar assinaturas.
3. **Funções `para_banco` e `do_banco`** em `persistence/orders.py` convertem os instantes; o banco guarda UTC sem fuso.
4. **Testes a mais:** `test_only_one_order_in_preparation`, `test_order_ids_are_not_reused`, `test_order_times_require_timezone`, `test_timestamp_conversion_round_trip`. Os auxiliares de teste que listam tabelas ignoram `sqlite_sequence`, criada pelo `AUTOINCREMENT`.
