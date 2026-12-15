# Design — #4 Criar banco, migrações e inicialização idempotente

Requisitos: [requirements.md](requirements.md). Status: **aprovado** em 29/11/2026 (rascunho de 28/11). Respostas do responsável no fim do arquivo.

## Visão geral
```mermaid
flowchart LR
  CreateApp["api.app.create_app"] -->|cria| Engine["persistence.database.create_engine_from"]
  CreateApp -->|lifespan| Init["persistence.initialization.initialize_database"]
  Init --> Alembic["migrations (Alembic)"]
  CreateApp -->|app.state| UowFactory["SqlAlchemyUnitOfWork (fábrica)"]
  Service["services (#5 em diante)"] -->|usa a interface| UowProto["services.unit_of_work.UnitOfWork"]
  UowFactory -. implementa .-> UowProto
  UowFactory --> Repos["SqlAlchemyMaquinaRepository / SqlAlchemyEstoqueRepository"]
  Repos --> Domain["domain: Maquina, EstadoMaquina, ItemEstoque, CAPACIDADES"]
```

Padrões aplicados, já decididos no ADR 0002: Repository (cada repository traduz linhas do banco em objetos do domínio) e Unit of Work (uma transação por operação de serviço). Os serviços dependem de uma interface (`typing.Protocol`), não do SQLAlchemy, o que mantém a regra de camadas de `tests/unit/test_architecture.py`.

## Arquivos
```text
alembic.ini                                        CLI do Alembic (sem URL; vem de Settings)
src/maquina_cafe/domain/machine.py                 EstadoMaquina, Maquina, MAQUINA_INICIAL
src/maquina_cafe/domain/stock.py                   ItemEstoque, CAPACIDADES (EST01)
src/maquina_cafe/services/unit_of_work.py          Protocols: UnitOfWork, MaquinaRepository, EstoqueRepository
src/maquina_cafe/persistence/database.py           create_engine_from(settings): eventos do SQLite
src/maquina_cafe/persistence/models.py             Base, MaquinaModel, ReservatorioModel
src/maquina_cafe/persistence/repositories.py       SqlAlchemyMaquinaRepository, SqlAlchemyEstoqueRepository
src/maquina_cafe/persistence/unit_of_work.py       SqlAlchemyUnitOfWork
src/maquina_cafe/persistence/initialization.py     initialize_database(engine)
src/maquina_cafe/persistence/migrations/env.py
src/maquina_cafe/persistence/migrations/script.py.mako
src/maquina_cafe/persistence/migrations/versions/0001_initial_schema.py
tests/unit/test_domain_machine_stock.py
tests/integration/test_database.py
tests/integration/test_unit_of_work.py
tests/integration/test_migrations.py
```

## Domínio
```python
class EstadoMaquina(StrEnum):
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


class ItemEstoque(StrEnum):  # valores iguais ao exemplo 9 do PDF
    AGUA = "agua"
    CAFE = "cafe"
    LEITE = "leite"
    CHOCOLATE = "chocolate"
    ACUCAR = "acucar"
    COPOS = "copos"


CAPACIDADES: Mapping[ItemEstoque, int]  # ml, g ou unidades: 2000, 500, 1000, 400, 300, 50
```
- Os limiares de alerta (EST01) entram na #6; receitas, nomes e tempos (CAT01) na #5.
- A limpeza pendente (RN07/RN08) pode ser derivada de `preparos_desde_limpeza >= 30`, sem coluna própria. Fica como nota para as specs de #10, #13 e #15; não é decidido aqui.

## Esquema (migração `0001_initial_schema`)
```sql
CREATE TABLE maquina (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  estado TEXT NOT NULL CHECK (estado IN ('PRONTA', 'PREPARANDO', 'AGUARDANDO_LIMPEZA', 'MANUTENCAO')),
  credito_centavos INTEGER NOT NULL CHECK (credito_centavos >= 0),
  preparos_desde_limpeza INTEGER NOT NULL CHECK (preparos_desde_limpeza >= 0)
);
CREATE TABLE reservatorio (
  item TEXT PRIMARY KEY CHECK (item IN ('agua', 'cafe', 'leite', 'chocolate', 'acucar', 'copos')),
  quantidade INTEGER NOT NULL CHECK (quantidade >= 0)
);
INSERT INTO maquina VALUES (1, 'PRONTA', 0, 0);
INSERT INTO reservatorio VALUES ('agua', 2000), ('cafe', 500), ('leite', 1000),
  ('chocolate', 400), ('acucar', 300), ('copos', 50);
```
Decisões:
- **Carga inicial dentro da migração.** O Alembic registra a versão aplicada na tabela `alembic_version`, então a carga roda uma única vez por banco: a idempotência vem do próprio versionamento. Os valores ficam escritos na migração, e não importados do domínio, porque uma migração é um retrato do momento em que foi criada; se a capacidade mudar no futuro, a mudança vira outra migração. `test_migration_seed_matches_domain_capacities` falha se a carga e `CAPACIDADES` divergirem.
- **Restrições só de integridade.** Os `CHECK` impedem valores impossíveis (negativos, estado ou item inexistente, segunda máquina). O máximo de R$ 50,00 e a capacidade de cada reservatório são regras de negócio (RN01, RN09) e ficam no domínio, como manda o steering. Repetir esses limites no banco obrigaria uma migração a cada mudança de regra.
- **Só o que já existe.** Preços (#5) e pedidos (#9) entram com migrações próprias; assim o grupo usa o fluxo de migração desde a primeira regra.
- **Cardápio no código.** Nomes, receitas e tempos de preparo ficam como constantes no domínio (#5) porque o PDF não prevê mudá-los com a máquina em uso e nenhuma rota os altera; no código são comparados direto com a tabela do PDF, sem banco nem migração. No banco ficam só os valores que mudam: preço (RN10), estoque, estado, contador e crédito.
- O modelo ORM espelha o SQL acima; a migração é escrita à mão a partir dele, não gerada sem revisão.

## Conexão (`persistence/database.py`)
Receita da documentação do SQLAlchemy para SQLite com pysqlite:
```python
engine = create_engine(settings.database_url, connect_args={"timeout": 5})


@event.listens_for(engine, "connect")
def _on_connect(dbapi_connection, _record):
    dbapi_connection.isolation_level = None  # SQLAlchemy controla o BEGIN
    dbapi_connection.execute("PRAGMA foreign_keys=ON")


@event.listens_for(engine, "begin")
def _on_begin(connection):
    connection.exec_driver_sql("BEGIN IMMEDIATE")
```
- O bloqueio de escrita é obtido na primeira instrução da transação. Por isso até uma consulta dentro da unidade de trabalho reserva o banco, o que serializa leitura-e-escrita de crédito, estoque e estado.
- Sem modo WAL: como quase todas as operações escrevem (até as consultas podem concluir um preparo vencido, ADR 0003), o ganho de leitores concorrentes é pequeno. Reavaliar se a CI ou a demonstração mostrarem espera por bloqueio.
- Caminho relativo em `sqlite:///maquina_cafe.db` é relativo à pasta onde a API inicia (README).

## Unidade de trabalho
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
    def __exit__(self, *exc_info: object) -> None: ...


UnitOfWorkFactory = Callable[[], UnitOfWork]
```
- `SqlAlchemyUnitOfWork.__enter__` abre uma `Session` e `session.begin()`; `__exit__` faz commit sem exceção e rollback com exceção, depois fecha a sessão. A exceção nunca é engolida.
- Repositories recebem a sessão e devolvem objetos do domínio (`Maquina`, `dict[ItemEstoque, int]`), nunca modelos ORM.
- `create_app` guarda a fábrica em `app.state.unit_of_work_factory`; as rotas (#5 em diante) a recebem por dependência do FastAPI e a passam aos serviços.
- Nomes: tipos do domínio em português; `UnitOfWork`, `Repository`, `get`, `save`, `set` são termos técnicos em inglês (Nomenclatura, 27/11). O ADR 0002 usa `unidade_de_trabalho()` como exemplo; o nome segue a convenção posterior.

## Inicialização
- `initialize_database(engine)` abre `engine.begin()`, coloca a conexão em `config.attributes["connection"]` e chama `alembic.command.upgrade(config, "head")` (receita "compartilhar uma conexão" da documentação do Alembic). A migração roda dentro de `BEGIN IMMEDIATE`: duas instâncias iniciando juntas se serializam, e a segunda encontra a versão já aplicada.
- `create_app` cria o engine e registra um `lifespan`: na subida, o aviso de workers e `initialize_database`; na descida, `engine.dispose()`. Criar a aplicação continua sem abrir o banco; só subir abre.
- **Aviso de vários processos** (ADR 0001, adendo de 29/11). `Settings` ganha `web_concurrency: int | None`, lido de `WEB_CONCURRENCY` por `Settings.from_env`. Diferente de `MAQUINA_CAFE_DATABASE_URL`, valor ausente, vazio ou não inteiro vira `None` sem erro: a variável é do uvicorn, e é ele quem recusa valor inválido. Na subida, se `web_concurrency > 1`, o logger `maquina_cafe` registra um aviso: "WEB_CONCURRENCY=4: este projeto suporta um único processo; com vários, cada processo aplica as migrações ao iniciar (ADR 0001, adendo de 29/11/2026)." A aplicação continua. Limite: `uvicorn --workers N` não define `WEB_CONCURRENCY` e não é detectado; a regra fica no README.
- `script_location = maquina_cafe.persistence:migrations` (forma "pacote:pasta" do Alembic), igual na aplicação e no `alembic.ini`. No uso pela CLI, o `env.py` lê a URL de `Settings.from_env()`. Só o modo online é suportado.
- Empacotamento: `migrations/` e `versions/` são encontradas como pacotes de namespace pelo `packages.find` do setuptools; `script.py.mako` entra por `package-data`. Uma etapa da CI gera o wheel (`pip wheel . --no-deps`) e confere que as migrações estão dentro.

## Dependências
SQLAlchemy e Alembic entram com `==` no `pyproject.toml` (ADR 0006). Versões candidatas conferidas nas releases do GitHub no dia da implementação; a primeira execução da CI confirma. O teste de fumaça passa a usar um banco em pasta temporária (`MAQUINA_CAFE_DATABASE_URL`), para não criar `maquina_cafe.db` na pasta da CI.

## Testes
Todos com SQLite em `tmp_path` (ADR 0006).

| Teste | Tipo | Verifica | Requisito |
|---|---|---|---|
| `test_stock_capacities_match_pdf` | unitário | `CAPACIDADES` igual ao EST01; seis itens; valores do exemplo 9 do PDF | 3.1 |
| `test_initial_machine` | unitário | `MAQUINA_INICIAL` é PRONTA, 0, 0 | 3.1 |
| `test_initial_state_full_stock` | integração | depois da primeira inicialização: máquina e seis reservatórios cheios | 3.1 |
| `test_initialization_idempotent` | integração | inicializar, alterar crédito e estoque pela unidade de trabalho, inicializar de novo: nada volta ao inicial | 3.2 |
| `test_restart_preserves_state` | integração | engine novo (e aplicação nova) no mesmo arquivo lê os valores alterados | 3.3 |
| `test_concurrent_initialization` | integração | duas threads inicializam o mesmo arquivo: sem erro, uma linha de máquina, versão `0001` | 3.4 |
| `test_unit_of_work_commits_on_success` | integração | alterações visíveis por conexão nova | 4.2 |
| `test_unit_of_work_rolls_back_on_error` | integração | exceção no meio do bloco: nada gravado, exceção propagada | 4.2, 4.3 |
| `test_write_transaction_takes_lock_at_begin` | integração | com uma transação aberta que só leu, outra conexão com `timeout=0` falha ao executar `BEGIN IMMEDIATE` ("database is locked"). Com `BEGIN` adiado a segunda conexão conseguiria; o teste é determinístico (corrigido em 30/11, [desvio 3](#desvios-da-implementação-30112026)) | 4.4 |
| `test_concurrent_increments_are_not_lost` | integração | duas threads somam 1 ao crédito 20 vezes cada; resultado 40 | 4.5 |
| `test_database_constraints` | integração | SQL direto com valores proibidos gera `IntegrityError` | 5.1 |
| `test_migration_seed_matches_domain_capacities` | integração | carga da migração igual a `CAPACIDADES` | 3.1 |
| `test_migrations_downgrade_and_upgrade` | integração | `upgrade head` → `downgrade base` → `upgrade head` | 2.4 |
| `test_alembic_cli_uses_settings` | integração | `command.upgrade` sem conexão compartilhada usa `MAQUINA_CAFE_DATABASE_URL` | 2.3 |
| `test_app_lifespan_initializes_database` | integração | `with TestClient(create_app(settings))` cria e inicializa o arquivo | 2.2 |
| `test_app_fails_when_database_cannot_open` | integração | URL para pasta inexistente: a subida falha com a URL na mensagem | 1.3 |
| `test_settings_reads_web_concurrency` | unitário | `"2"` → 2; ausente, `""`, `"abc"` → `None`; nunca lança erro | 2.6 |
| `test_startup_warns_when_web_concurrency_above_one` | integração | com `caplog`: `WEB_CONCURRENCY=2` gera um aviso com o valor e a aplicação responde; `1` e ausente não geram aviso | 2.6 |

Cobertura esperada: 100% de linhas e ramos do código desta issue, incluindo `env.py`.

## Riscos
| Risco | Mitigação |
|---|---|
| Ambiente do agente não instala SQLAlchemy nem Alembic | CI do PR; nada é declarado como testado antes do run verde |
| `isolation_level = None` e o evento `begin` mudarem de comportamento em versões novas do Python ou do SQLAlchemy | Versões fixadas; `test_write_transaction_takes_lock_at_begin` falha se o `BEGIN IMMEDIATE` deixar de ser emitido |
| Testes de concorrência instáveis | O teste de bloqueio é determinístico; o de incrementos só verifica o resultado final, que não depende da ordem das threads |
| Arquivo SQLite bloqueado no Windows ao apagar a pasta temporária | `engine.dispose()` ao fim de cada teste |

## Respostas do responsável (29/11/2026)
1. Esquema: aprovado; só máquina e os seis reservatórios nesta migração; preços na #5 e pedidos na #9, cada um com sua migração.
2. Cardápio: aprovado; nomes, receitas e tempos como constantes no código; no banco só o que muda (preço, estoque, estado, contador, crédito). Nota em "Esquema".
3. Migrações na inicialização: aprovadas, com a ressalva do ADR 0001 (adendo de 29/11): um único processo, aviso se `WEB_CONCURRENCY` > 1.
4. #4 e #18 no mesmo PR (#32), como #2 e #3; se a implementação precisar de PR próprio, ele é empilhado sobre o #32.

## Desvios da implementação (30/11/2026)
Registrados antes da revisão do PR da parte 1.

1. **Três PRs em vez de um.** A rodada de 30/11 limita cada PR de código a 400 linhas (src/, tests/, scripts/ e configuração; Markdown fora). A #4 inteira passa de 1.000 linhas, então vira três PRs em sequência, cada um a partir de `main` atualizada:
   - parte 1, `feature/banco-esquema-inicializacao`: domínio da máquina e do estoque, `create_engine_from`, migração `0001`, `initialize_database` (396 linhas);
   - parte 2, `feature/banco-migracoes-cli`: CLI do Alembic (`alembic.ini`, `database_url_from_env`, `script.py.mako`), modelos ORM, `package-data` e etapa do wheel na CI, inicialização simultânea;
   - parte 3, `feature/banco-unidade-de-trabalho`: unidade de trabalho, repositories, `lifespan` em `create_app`, `WEB_CONCURRENCY`, erro de banco indisponível com a URL, incrementos concorrentes.
2. **SQLAlchemy 2.1.9 e Alembic 1.20.1**, conferidos em 30/11 com as fontes das releases no GitHub. A receita `isolation_level = None` + evento `begin` com `BEGIN IMMEDIATE` continua válida no 2.1.9. A opção nova `connect_args={"autocommit": False}` (Python 3.12) emite um `BEGIN` adiado, que não reserva a escrita no início, e por isso não é usada.
3. **Teste do bloqueio corrigido.** Em `test_write_transaction_takes_lock_at_begin`, a segunda conexão tenta `BEGIN IMMEDIATE` com `timeout=0`. A versão anterior da spec usava uma escrita em autocommit, que também seria bloqueada por um `BEGIN` adiado depois da leitura e não distinguia os dois casos.
4. **`create_engine_from(database_url: str)`**, não `(settings)`. Os testes de persistência não dependem dos campos que a #12 torna obrigatórios em `Settings`. Pelo mesmo motivo, a CLI (parte 2) lê só `MAQUINA_CAFE_DATABASE_URL` com `database_url_from_env`, e não `Settings.from_env()`.
5. **Cobertura medida por pasta** (`--cov=src/maquina_cafe`, também em `[tool.coverage.run]`). O Alembic carrega `env.py` e as revisões pelo caminho do arquivo; medindo pelo nome do pacote, esses arquivos ficavam fora do relatório. A mudança só acrescenta arquivos à medição; o limite de 75% continua o mesmo.
6. **`env.py` da parte 1 só aceita a conexão compartilhada** de `initialize_database`; sem ela, ou com `--sql`, levanta `RuntimeError`. A CLI entra na parte 2.
7. **Restrições com nome** (`ck_maquina_unica`, `ck_maquina_estado`, `ck_maquina_credito`, `ck_maquina_preparos`, `ck_reservatorio_item`, `ck_reservatorio_quantidade`), para migrações futuras em modo batch poderem referenciá-las.
8. **Revisões numeradas.** `0001` é a primeira; `0002` fica reservada para preços (#5) e `0003` para pedidos (#9). O Ruff ignora N999 só em `migrations/versions/`.
9. **Testes a mais:** `test_connection_enables_foreign_keys_and_lock_timeout` (requisito 1.2, `PRAGMA foreign_keys` = 1 e `busy_timeout` = 5000) e um teste de conexão compartilhada obrigatória no `env.py`, trocado na parte 2 por `test_alembic_cli_uses_settings`, quando o `env.py` passou a aceitar a CLI.
10. **Parte 3 em dois PRs** (480 linhas juntas): 3a com interfaces, unidade de trabalho e repositories; 3b com `create_app`, `get_unit_of_work_factory` e o aviso de `WEB_CONCURRENCY`. A 3b espera a [P12] parte 2, dona de `api/dependencies.py`.
11. **`persistence.runtime.Database`** junta engine, `initialize_database`, a fábrica de unidades de trabalho e `dispose`. A camada `api` não pode importar SQLAlchemy (teste de camadas), então `create_app` recebe o banco por esta classe e não por `create_engine_from`.
12. **`MissingSeedError`**: repository que não encontra a linha 1 de `maquina` ou um dos seis reservatórios lança este erro técnico (vira 500) em vez de inventar um valor.
13. **`initialize_database` levanta `DatabaseUnavailableError`** (com a URL, sem senha) quando o banco não abre; usado pela subida da aplicação (parte 3b).
