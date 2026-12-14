# Contratos da onda 2

> **Registro histórico (30/11/2026).** Este arquivo orientou a execução paralela da onda 2 e não é mais atualizado. Todas as issues e rotas que ele cita estão em `main` desde 09/12/2026; situação final no [CONTEXT](../CONTEXT.md#estado-atual) e na [matriz](../rastreabilidade.md).

Atualizado em 30/11/2026. Interfaces públicas que uma issue publica e outras usam antes de a dona ser mesclada ("código contra contrato", [kickoff](../kickoff.md#código-contra-contrato)). Cada contrato tem um identificador C-xx, a issue dona, as consumidoras, a assinatura e o risco de integração se a dona mudar a assinatura.

Fonte das assinaturas: specs em `.kiro/specs/` ([índice](../specs/wave-2/README.md)) e o código já em PR. Quando spec e este arquivo divergirem, vale este arquivo, e a divergência é um defeito a corrigir nos dois.

## Regras
1. **A dona não muda assinatura sozinha.** Mudança de nome, parâmetro, tipo de retorno, exceção lançada, campo de JSON ou revisão de migração exige, no mesmo PR: atualizar este arquivo, comentar em cada issue consumidora com `@responsável` e listar a mudança na seção "Limitações e riscos" do PR.
2. **Acrescentar é permitido** (método novo, atributo novo na unidade de trabalho, campo opcional) sem aviso, desde que nada existente mude.
3. **Consumidora não inventa.** Precisa de algo que não está aqui? Comente na issue dona e no PR deste arquivo; não crie uma assinatura parecida no próprio código.
4. **Esboço só do contrato.** Enquanto a dona não está em `main`, a consumidora pode criar no próprio PR só o que está aqui, com a mesma assinatura, num commit `chore: stub <C-xx> until <issue> merges`, e apagar o esboço depois do merge da dona.
5. **Situação** de cada contrato: *em PR* (código pronto, aguardando revisão), *em branch* (código pronto, PR depois de outro), *spec* (só no design).

## Resumo
| Id | O que é | Dona | Situação | Consumidoras |
|---|---|---|---|---|
| C-01 | Tipos da máquina e do estoque | [P04] parte 1 | em PR (#41) | P05, P06, P07, P09, P10, P11, P13, P14, P15, P19 |
| C-02 | Esquema, cadeia de migrações, `initialize_database` | [P04] parte 1 | em PR (#41) | P04 partes 2 e 3, P05, P09, P19 |
| C-03 | Unidade de trabalho e repositories | [P04] parte 3 | spec (#4) | P05, P06, P07, P08, P09, P10, P11, P13, P14, P15, P16, P17, P19, #36 |
| C-04 | `ApiModel`, `ROUTERS`, campos de `Settings` | [P12] partes 1 e 2 | parte 1 em PR (#40); parte 2 em branch | todas as issues com rota |
| C-05 | Relógio injetável | [P12] partes 1 e 2 | parte 1 em PR (#40) | P07, P08, P09, P10, P11, P13, P14, P15, P17, P19 |
| C-06 | `require_operator` e fixture `auth_headers` | [P12] parte 2 | em branch | P06, P13, P14, P15, P16, P17 |
| C-07 | `atualizar_preparo` | esboço [P07], corpo [P10] | spec | P07, P08, P09, P10, P11, P13, P14, P15, P19 |
| C-08 | Cardápio, consumo, disponibilidade, preços | [P05] | spec (PR #42) | P09, P10, P11, P16, P17 |
| C-09 | Crédito e guarda do cliente | [P07] | spec (PR #42) | P08, P09 |
| C-10 | Tabela de transições de estado | [P09] | spec, ADR 0008 aceito | P10, P11, P13, P15 |
| C-11 | Pedido, aceite, repository, `POST /pedidos` | [P09] | spec (PR #42) | P10, P11, P17, P19, #36 |
| C-12 | Formato dos instantes na API | [P12] parte 2 | em branch | P09, P10, P11, P17 |
| C-13 | Conclusão do preparo e `GET /pedidos/{id}` | [P10] | spec (PR #42) | P11, P15, P19 |
| C-14 | Manutenção e limpeza pendente | [P13] | spec (PR #42) | P14, P15 |
| C-15 | Serviço de crédito, `POST /credito`, `GET /status` | [P07] | spec (PR #42) | P08, P10, P13, P19 |

## C-01 — Tipos da máquina e do estoque
Dona: [P04] Criar banco, migrações e inicialização idempotente (#4), parte 1. Consumidoras: [P05], [P06], [P07], [P09], [P10], [P11], [P13], [P14], [P15], [P19].
```python
# domain/machine.py
class EstadoMaquina(StrEnum):  # valor = nome
    PRONTA = "PRONTA"
    PREPARANDO = "PREPARANDO"
    AGUARDANDO_LIMPEZA = "AGUARDANDO_LIMPEZA"
    MANUTENCAO = "MANUTENCAO"


@dataclass(frozen=True)
class Maquina:
    estado: EstadoMaquina
    credito_centavos: int
    preparos_desde_limpeza: int


MAQUINA_INICIAL = Maquina(EstadoMaquina.PRONTA, 0, 0)


# domain/stock.py
class ItemEstoque(StrEnum):
    AGUA = "agua"
    CAFE = "cafe"
    LEITE = "leite"
    CHOCOLATE = "chocolate"
    ACUCAR = "acucar"
    COPOS = "copos"


CAPACIDADES: Mapping[ItemEstoque, int]  # 2000, 500, 1000, 400, 300, 50
```
Mudar com `dataclasses.replace(maquina, campo=valor)`; nunca mutar.

**Risco se mudar:** os valores dos enums estão gravados no banco e nos `CHECK` da migração `0001`; renomear exige migração. Renomear um campo de `Maquina` quebra todos os serviços e o repository da [P04] parte 3.

## C-02 — Esquema, migrações e inicialização
Dona: [P04] parte 1. Consumidoras: [P04] partes 2 e 3, [P05], [P09], [P19].
```python
# persistence/database.py: FK ligadas, espera de 5 s por bloqueio, BEGIN IMMEDIATE
def create_engine_from(database_url: str) -> Engine: ...


# persistence/initialization.py
SCRIPT_LOCATION = "maquina_cafe.persistence:migrations"


def alembic_config() -> Config: ...


# Idempotente, numa única transação
def initialize_database(engine: Engine) -> None: ...
```
- Tabelas: `maquina(id=1, estado, credito_centavos, preparos_desde_limpeza)`, `reservatorio(item, quantidade)`.
- **Cadeia de revisões:** `0001_initial_schema` ([P04]) → `0002_price_table` ([P05]) → `0003_order_table` ([P09]). Próxima livre: `0004`. Criar com `alembic revision --rev-id 0004 -m "..."` (a CLI chega na [P04] parte 2).
- Restrições com nome `ck_<tabela>_<nome>`.

**Risco se mudar:** `down_revision` errado ou dois PRs com a mesma revisão geram duas "heads"; `upgrade head` falha e a API não inicia. Reservar a revisão aqui antes de criar.

## C-03 — Unidade de trabalho e repositories
Dona: [P04] parte 3. Consumidoras: [P05], [P06], [P07], [P08], [P09], [P10], [P11], [P13], [P14], [P15], [P16], [P17], [P19], #36.
```python
# services/unit_of_work.py (sem SQLAlchemy)
class MaquinaRepository(Protocol):
    def get(self) -> Maquina: ...
    def save(self, maquina: Maquina) -> None: ...


class EstoqueRepository(Protocol):
    def get_all(self) -> dict[ItemEstoque, int]: ...
    def set(self, item: ItemEstoque, quantidade: int) -> None: ...


class UnitOfWork(Protocol):
    maquina: MaquinaRepository
    estoque: EstoqueRepository

    def __enter__(self) -> Self: ...

    # Commit sem exceção, rollback com exceção; não engole a exceção
    def __exit__(self, *exc_info: object) -> None: ...


UnitOfWorkFactory = Callable[[], UnitOfWork]


# persistence/unit_of_work.py
class SqlAlchemyUnitOfWork:
    def __init__(self, engine: Engine) -> None: ...


# api/dependencies.py: devolve app.state.unit_of_work_factory
def get_unit_of_work_factory(request: Request) -> UnitOfWorkFactory: ...
```
- Fixture `uow_factory` em `tests/integration/conftest.py`: fábrica ligada ao banco de teste já inicializado.
- Testes de falha no meio da transação substituem a fábrica com `app.dependency_overrides[get_unit_of_work_factory]`.
- Atributos acrescentados por outras issues: `precos: PrecoRepository` ([P05]), `pedidos: PedidoRepository` ([P09]).

**Risco se mudar:** é o contrato com mais consumidoras. Mudar a semântica de `__exit__` (por exemplo, commit explícito) muda a atomicidade de todas as operações (ADR 0002). Renomear `get`/`save`/`set` quebra todos os serviços e os fakes de teste.

## C-04 — Base da API e configuração
Donas: [P12] Autenticar e autorizar operador (#12), parte 1 (`Settings`, PR #40) e parte 2 (`ApiModel`, `ROUTERS`). Consumidoras: todas as issues com rota.
```python
# api/schemas.py: snake_case no Python, camelCase no JSON
class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


# api/routes/__init__.py: create_app inclui todos; cada issue acrescenta o seu
ROUTERS: tuple[APIRouter, ...]


# config.py
@dataclass(frozen=True)
class Settings:
    operador_usuario: str
    operador_senha: str  # fora do repr
    jwt_secret: str  # fora do repr, >= 32 bytes
    database_url: str = "sqlite:///maquina_cafe.db"
    # web_concurrency: int | None = None  ([P04] parte 3)
```
- Um módulo de rotas por recurso, com nome em inglês: `api/routes/login.py` ([P12]), `products.py` ([P05]), `credit.py` ([P07]), `orders.py` ([P09], [P10], [P11]), `maintenance.py` ([P13]).
- Respostas com dinheiro usam `ReaisSaida`; entradas, `ReaisEntrada` (#18).

**Risco se mudar:** trocar o gerador de alias muda o nome de todos os campos do JSON e quebra os testes de corpo bruto. Acrescentar campo obrigatório em `Settings` quebra a fixture `settings` e o teste de fumaça.

## C-05 — Relógio injetável
Dona: [P12] parte 1 (PR #40) e parte 2 (`get_clock`). Consumidoras: [P07], [P08], [P09], [P10], [P11], [P13], [P14], [P15], [P17], [P19].
```python
# services/clock.py
class Clock(Protocol):
    def now(self) -> datetime: ...  # sempre com fuso (UTC)


class SystemClock: ...


# api/app.py: guarda o relógio em app.state.clock
def create_app(settings: Settings | None = None, *, clock: Clock | None = None) -> FastAPI: ...


# api/dependencies.py
def get_clock(request: Request) -> Clock: ...
```
- Fixture `clock` em `tests/conftest.py`: `FakeClock` com `now()` e `advance(seconds)`, início em 30/11/2026 17:00:00 UTC (14:00 em Brasília). Fixture `client` cria a aplicação com esse relógio.

**Risco se mudar:** `now()` sem fuso faz a comparação com os instantes gravados lançar `TypeError`. Trocar o início do `FakeClock` muda os corpos esperados nos testes de [P09], [P10] e [P11].

## C-06 — Operador autenticado
Dona: [P12] parte 2. Consumidoras: [P06], [P13], [P14], [P15], [P16], [P17].
```python
# api/dependencies.py: usuário do token; InvalidTokenError vira 401 NAO_AUTORIZADO
def require_operator(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    tokens: Annotated[TokenService, Depends(get_token_service)],
) -> str: ...


Operador = Annotated[str, Depends(require_operator)]
```
- 401 traz `WWW-Authenticate: Bearer`. Login: `POST /operador/login` `{"usuario", "senha"}` → 200 `{"token", "tipo": "Bearer", "expiraEm"}`; credenciais erradas → 401 `CREDENCIAIS_INVALIDAS`.
- Fixture `auth_headers` em `tests/integration/conftest.py`: `{"Authorization": "Bearer <token>"}` válido para o relógio de teste.

**Risco se mudar:** trocar a dependência por middleware tira a segurança `bearerAuth` do OpenAPI de cada rota e muda a ordem 401 × 400 documentada na [P13].

## C-07 — Atualizar preparo antes de decidir
Esboço: [P07] Inserir crédito e validar limites (#7). Corpo: [P10] Concluir preparo e controlar estados (#10). Consumidoras: [P07], [P08], [P09], [P10], [P11], [P13], [P14], [P15], [P19].
```python
# services/preparation.py
def atualizar_preparo(uow: UnitOfWork, agora: datetime) -> Maquina: ...
```
- **Regra:** todo serviço que lê ou muda estado, crédito ou pedidos chama `atualizar_preparo(uow, clock.now())` primeiro, dentro da mesma unidade de trabalho, e usa a `Maquina` devolvida.
- Esboço da [P07]: `return uow.maquina.get()`. Corpo da [P10]: conclui o pedido vencido, soma 1 ao contador, aplica `estado_apos_conclusao`; idempotente.
- Módulo em inglês (`preparation.py`), pela regra de nomes; o kickoff de 30/11 citava `preparo.py`.

**Risco se mudar:** passar a receber o relógio em vez do instante muda a chamada em oito serviços. Um serviço que esquecer a chamada recusa pedido ou crédito com `MAQUINA_OCUPADA` depois do fim do preparo (ADR 0003 item 5).

## C-08 — Cardápio e preços
Dona: [P05] Implementar cardápio e disponibilidade (#5). Consumidoras: [P09], [P10], [P11], [P16], [P17].
```python
# domain/catalog.py
PORCAO_ACUCAR_G = 5
MAX_PORCOES_ACUCAR = 3


@dataclass(frozen=True)
class Receita:
    id: int
    nome: str
    ingredientes: Mapping[ItemEstoque, int]
    tempo_preparo_s: int
    preco_pdf_centavos: int


CARDAPIO: tuple[Receita, ...]  # ids 1..5


# ProdutoNaoEncontradoError se o id não existir
def obter_receita(produto_id: int) -> Receita: ...


# Receita + açúcar escolhido + 1 copo
def consumo(receita: Receita, porcoes_acucar: int) -> dict[ItemEstoque, int]: ...


def disponivel(receita: Receita, estoque: Mapping[ItemEstoque, int]) -> bool: ...


# services/unit_of_work.py (junto das outras interfaces, para evitar import circular)
class PrecoRepository(Protocol):
    # Centavos; ProdutoNaoEncontradoError se não houver linha
    def get(self, produto_id: int) -> int: ...
    def get_all(self) -> dict[int, int]: ...
    def set(self, produto_id: int, preco_centavos: int) -> None: ...


# services/catalog.py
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
- `uow.precos`; migração `0002_price_table`; `GET /produtos` (rotas, abaixo).

**Risco se mudar:** se `consumo` deixar de incluir açúcar ou copo, a [P09] aceita pedido sem copo. Se `PrecoRepository.get` devolver reais em vez de centavos, todo débito fica errado por 100×.

## C-09 — Crédito e guarda do cliente
Dona: [P07]. Consumidoras: [P08], [P09].
```python
# domain/credit.py
DENOMINACOES_CENTAVOS: frozenset[int]  # {50, 100, 200, 500, 1000, 2000}
LIMITE_CREDITO_CENTAVOS = 5000


# Ordem: denominação → estado → limite
def inserir_credito(maquina: Maquina, valor_centavos: int) -> Maquina: ...


# domain/guards.py
# PREPARANDO → MaquinaOcupadaError; MANUTENCAO → MaquinaEmManutencaoError;
# AGUARDANDO_LIMPEZA → LimpezaPendenteError
def exigir_pronta(estado: EstadoMaquina) -> None: ...
```
**Risco se mudar:** `exigir_pronta` define os códigos 409/503 do cliente em `POST /credito` e `POST /pedidos` (D-4a); mudar a tradução muda os dois endpoints de uma vez.

## C-10 — Transições de estado (ADR 0008, aceito)
Dona: [P09] Aceitar pedido e debitar atomicamente (#9). Consumidoras: [P10], [P11], [P13], [P15].
```python
# domain/state.py
class EventoMaquina(StrEnum):
    PEDIDO_ACEITO = "PEDIDO_ACEITO"
    PREPARO_CONCLUIDO = "PREPARO_CONCLUIDO"
    PEDIDO_CANCELADO = "PEDIDO_CANCELADO"
    ENTRAR_MANUTENCAO = "ENTRAR_MANUTENCAO"
    SAIR_MANUTENCAO = "SAIR_MANUTENCAO"
    LIMPEZA_REGISTRADA = "LIMPEZA_REGISTRADA"


TRANSICOES: Mapping[tuple[EstadoMaquina, EventoMaquina], EstadoMaquina]  # 7 pares


# EstadoInvalidoError para par fora da tabela
def transicionar(
    estado: EstadoMaquina, evento: EventoMaquina, *, limpeza_pendente: bool = False
) -> EstadoMaquina: ...


# RN07 (#15): AGUARDANDO_LIMPEZA na 30ª conclusão desde a última limpeza
def estado_apos_conclusao(maquina: Maquina) -> EstadoMaquina: ...
```
**Risco se mudar:** renomear um evento quebra as quatro consumidoras. Mudar `estado_apos_conclusao` antes da [P15] antecipa RN07 sem o fluxo de limpeza e deixa a máquina presa em AGUARDANDO_LIMPEZA.

## C-11 — Pedido
Dona: [P09]. Consumidoras: [P10], [P11], [P17], [P19], #36.
```python
# domain/order.py
class StatusPedido(StrEnum):
    EM_PREPARO = "EM_PREPARO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"


@dataclass(frozen=True)
class Pedido:
    id: int | None
    produto_id: int
    acucar: int
    preco_centavos: int
    status: StatusPedido
    criado_em: datetime  # UTC com fuso, segundos inteiros
    previsao_termino: datetime  # UTC com fuso, segundos inteiros
    concluido_em: datetime | None = None
    cancelado_em: datetime | None = None

    # concluido_em = previsao_termino
    def concluir(self) -> "Pedido": ...

    # PedidoNaoCancelavelError fora de EM_PREPARO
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
) -> AceitePedido: ...


def truncar_no_segundo(instante: datetime) -> datetime: ...
def arredondar_para_cima_no_segundo(instante: datetime) -> datetime: ...


# services/unit_of_work.py (junto das outras interfaces)
class PedidoRepository(Protocol):
    def add(self, pedido: Pedido) -> Pedido: ...
    def get(self, pedido_id: int) -> Pedido | None: ...
    def get_em_preparo(self) -> Pedido | None: ...
    def save(self, pedido: Pedido) -> None: ...


# services/orders.py
@dataclass(frozen=True)
class PedidoCriado:
    pedido: Pedido
    produto: str
    credito_restante_centavos: int


class PedidoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def criar(self, produto_id: int, porcoes_acucar: int) -> PedidoCriado: ...
```
- `uow.pedidos`; migração `0003_order_table` (tabela `pedido`, índice único parcial `ux_pedido_um_em_preparo`).

**Risco se mudar:** o relatório ([P17]) soma `preco_centavos` dos pedidos com `concluido_em` no período; mudar o significado de `concluido_em` (por exemplo, instante da consulta em vez da previsão) muda o faturamento de cada período. Remover o índice parcial tira a segunda barreira testada na #36.

## C-12 — Instantes na API
Dona: [P12] parte 2. Consumidoras: [P09], [P10], [P11], [P17].
```python
# api/time.py
API_TIMEZONE = timezone(timedelta(hours=-3), "America/Sao_Paulo")


# "2026-11-30T14:30:12-03:00"; ValueError sem fuso; trunca microssegundos
def format_instant(instante: datetime) -> str: ...
```
**Risco se mudar:** os testes de corpo bruto de [P09], [P10] e [P11] comparam o texto exato. Trocar para UTC (`Z`) muda todos os exemplos do OpenAPI.

## C-13 — Conclusão do preparo e consulta do pedido
Dona: [P10]. Consumidoras: [P11], [P15], [P19].
```python
# services/preparation.py: corpo de atualizar_preparo (C-07)
# services/orders.py
@dataclass(frozen=True)
class PedidoConsultado:
    pedido: Pedido
    produto: str


class PedidoService:
    # PedidoNaoEncontradoError se o id não existir
    def consultar(self, pedido_id: int) -> PedidoConsultado: ...
```
**Risco se mudar:** a [P11] depende de `atualizar_preparo` concluir em `agora >= previsao_termino` (corrida cancelar × terminar); mudar para `>` muda o resultado do cancelamento no instante exato.

## C-14 — Manutenção
Dona: [P13] Entrar e sair da manutenção (#13). Consumidoras: [P14], [P15].
```python
# domain/machine.py (desde a #15; domain/maintenance.py reexporta os dois nomes)
LIMITE_PREPAROS_LIMPEZA = 30


# preparos_desde_limpeza >= 30
def limpeza_pendente(maquina: Maquina) -> bool: ...


# EstadoInvalidoError fora de PRONTA e AGUARDANDO_LIMPEZA
def entrar_manutencao(maquina: Maquina) -> Maquina: ...


# PRONTA ou AGUARDANDO_LIMPEZA; EstadoInvalidoError fora de MANUTENCAO
def sair_manutencao(maquina: Maquina) -> Maquina: ...


# services/maintenance.py
class AcaoManutencao(StrEnum):
    ENTRAR = "ENTRAR"
    SAIR = "SAIR"


class ManutencaoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def executar(self, acao: AcaoManutencao) -> EstadoMaquina: ...
```
**Risco se mudar:** a [P15] zera o contador e precisa de `limpeza_pendente` com o mesmo limite; um limite diferente entre saída e conclusão deixa a máquina oscilar entre PRONTA e AGUARDANDO_LIMPEZA.

## C-15 — Serviço de crédito e status
Dona: [P07]. Consumidoras: [P08] (acrescenta `devolver_troco`), [P10], [P13] e [P19] (usam `GET /status` nos testes).
```python
# services/credit.py
@dataclass(frozen=True)
class StatusMaquina:
    estado: EstadoMaquina
    credito_centavos: int


class CreditoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def inserir(self, valor_centavos: int) -> int: ...
    def status(self) -> StatusMaquina: ...

    # [P08]: valor devolvido e saldo (0) em centavos
    def devolver_troco(self) -> Troco: ...
```
**Risco se mudar:** os testes de [P10] e [P13] leem o estado por `GET /status`; mudar o corpo (`estado`, `credito`) quebra esses testes.

## Rotas
A coluna "Situação em 30/11" é histórica. Os três corpos marcados "definido depois" vieram das specs escritas depois desta tabela; as 14 rotas estão em `main` desde 09/12/2026, com o contrato em [docs/api/openapi.yaml](../api/openapi.yaml).

| Método e rota | Dona | Contrato | Corpo de entrada → saída (sucesso) | Situação em 30/11 |
|---|---|---|---|---|
| `GET /produtos` | [P05] | C-08 | — → 200 `[{id, nome, preco, tempoPreparoSegundos, disponivel}]` | spec |
| `GET /status` | [P07] (decidido em 30/11) | C-15 | — → 200 `{estado, credito}` | spec |
| `POST /credito` | [P07] | C-15 | `{valor}` → 200 `{credito}` | spec |
| `POST /troco` | [P08] | C-15 | — → 200 `{valorDevolvido, credito}` | sem spec |
| `POST /pedidos` | [P09] | C-11 | `{produtoId, acucar}` → 201 `{id, produto, acucar, status, preco, creditoRestante, previsaoTermino}` | spec |
| `GET /pedidos/{id}` | [P10] (decidido em 30/11) | C-13 | — → 200 `{id, produto, acucar, status, preco, previsaoTermino}` | spec |
| `POST /pedidos/{id}/cancelar` | [P11] | — | — → 200 `{id, status, valorDevolvido, credito}` | spec |
| `POST /operador/login` | [P12] parte 2 | C-06 | `{usuario, senha}` → 200 `{token, tipo, expiraEm}` | em branch |
| `GET /operador/estoque` | [P06] | — | — → 200 `{reservatorios: [{item, atual, capacidade, nivelBaixo}]}` (exemplo 9 do PDF) | sem spec |
| `POST /operador/estoque/reabastecer` | [P14] | — | `{item, quantidade}` → 200 `{item, atual, capacidade, nivelBaixo}` (definido depois, na spec da [P14]) | sem spec |
| `PUT /operador/produtos/{id}/preco` | [P16] | — | `{preco}` → 200 `{id, nome, preco, tempoPreparoSegundos, disponivel}` (definido depois, na spec da [P16]) | sem spec |
| `POST /operador/manutencao` | [P13] | C-14 | `{acao}` → 200 `{estado}` | spec |
| `POST /operador/limpeza` | [P15] | — | — → 200 `{estado, preparosDesdeLimpeza}` (definido depois, na spec da [P15]) | sem spec |
| `GET /operador/relatorio` | [P17] | — | `?from&to` → 200 (formato proposto em `docs/api/openapi.yaml`) | contrato parcial |

Erros: envelope e códigos do [ADR 0003](../adr/0003-modelo-de-erros.md); exceções da [spec da #18](../../.kiro/specs/18-contrato-erros/design.md#exceções-de-domínio).

## Arquivos que mais de uma issue altera
Conflitos previstos e como resolver. Quem for mesclado depois atualiza a branch com `main` e resolve.

| Arquivo | Issues | Conflito | Resolução |
|---|---|---|---|
| `pyproject.toml` (dependências) | [P04] parte 1 (#41), [P12] parte 1 (#40) | evitado: o #40 acrescenta `pyjwt` antes de `uvicorn` e o #41 acrescenta `alembic` e `sqlalchemy` depois (merge simulado sem conflito em 30/11) | próximas dependências entram no fim da lista; a [P04] parte 2 apaga o comentário desatualizado |
| `api/routes/__init__.py` (`ROUTERS`) | [P05], [P07], [P09], [P13] | cada uma acrescenta um router na mesma tupla | manter todos, em ordem de merge |
| `services/unit_of_work.py`, `persistence/unit_of_work.py` | [P05] (`precos`), [P09] (`pedidos`) | uma linha cada, no mesmo lugar | manter as duas; a [P09] depende da [P05] |
| `api/routes/orders.py`, `services/orders.py` | [P09], [P10], [P11] | rotas e métodos novos no fim | sequenciais pela dependência; cada uma acrescenta no fim |
| `api/dependencies.py` | [P12] parte 2, [P04] parte 3 | funções novas no mesmo arquivo | quem vier depois acrescenta no fim |
| `CHANGELOG.md`, `docs/CONTEXT.md`, `docs/rastreabilidade.md`, `docs/quality-report.md` | todas | linhas novas no mesmo ponto | cada PR acrescenta só as próprias linhas; na dúvida, manter as duas versões |
