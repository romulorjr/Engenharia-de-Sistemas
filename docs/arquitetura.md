# Arquitetura

Status: **código final**, conferido em 14/12/2026 com `main` no commit `3d0c2a1`. O diagrama de componentes de uma página e a justificativa dos padrões estão no [documento de projeto](documento-de-projeto.md) (E04). Esta página mostra como a aplicação é montada, o caminho de uma requisição, as regras de camadas e a página de demonstração.

## Composição da aplicação
```mermaid
flowchart LR
  Uvicorn["uvicorn --factory"] --> CreateApp["api.app.create_app(settings, clock)"]
  TestClient["TestClient (testes)"] --> CreateApp
  CreateApp --> Settings["config.Settings.from_env()"]
  CreateApp --> Clock["services.clock.SystemClock (relógio falso nos testes)"]
  CreateApp --> Tokens["api.auth.TokenService: JWT HS256 de 1 h"]
  CreateApp --> Handlers["api.errors.register_error_handlers"]
  CreateApp --> OpenAPI["api.openapi.install_openapi"]
  CreateApp --> Resp["api.responses.MoneyJSONResponse"]
  CreateApp --> Routers["api.routes.ROUTERS: login, products, credit, orders, maintenance, stock, report"]
  CreateApp --> Demo["StaticFiles em /demo: api/static/demo"]
  CreateApp -- "lifespan" --> Db["persistence.runtime.Database"]
  Db --> Init["persistence.initialization.initialize_database"]
  Init --> Mig["Alembic: 0001, 0002, 0003"]
  Db -- "app.state.unit_of_work_factory" --> Uow["persistence.unit_of_work.SqlAlchemyUnitOfWork"]
  Routers --> Deps["api.dependencies: require_operator, get_clock, get_token_service, get_unit_of_work_factory"]
  Deps --> Tokens
  Routers --> Services["services: CardapioService, CreditoService, PedidoService, EstoqueService, ManutencaoService, RelatorioService"]
  Services --> Prep["services.preparation.atualizar_preparo"]
  Services --> Domain["domain: regras, tabela de estados, exceções"]
  Services --> UowP["services.unit_of_work: UnitOfWork e repositories (Protocol)"]
  Uow -. "implementa" .-> UowP
  Uow --> Repos["repositories: maquina, estoque, precos, pedidos"]
  Repos --> Banco[("SQLite: maquina, reservatorio, preco, pedido")]
  Mig --> Banco
```

- `api.app.create_app` é o único ponto de composição. Recebe `Settings` (ou lê do ambiente) e o relógio, guarda em `app.state` a configuração, o relógio, o `TokenService` e a fábrica de unidades de trabalho, registra os tradutores de erro, inclui os sete routers de `api.routes.ROUTERS`, ajusta o OpenAPI e monta `/demo` se a pasta da página existir. Criar a aplicação não abre o banco: a subida (`lifespan`) aplica as migrações, e a descida fecha o engine.
- `config.Settings` é imutável. Sem `OPERADOR_USUARIO`, `OPERADOR_SENHA` e `JWT_SECRET` (pelo menos 32 bytes), ou com variável vazia, `InvalidSettingsError` impede a subida.
- Cada módulo de `api/routes/` valida o formato da requisição com modelos Pydantic (`api.schemas.ApiModel`, camelCase no JSON), recebe as dependências por `api.dependencies` e chama um serviço. As rotas `/operador/*`, exceto o login, exigem `require_operator`.
- Os serviços de `services/` coordenam uma operação: abrem uma unidade de trabalho, chamam `atualizar_preparo`, aplicam as regras do domínio e gravam. Leem a hora só pelo `Clock` injetado.
- `domain/` tem as regras RN01 a RN12 como funções sobre dataclasses imutáveis (`Maquina`, `Pedido`, `Receita`), a tabela de transições (`domain/state.py`, ADR 0008) e as exceções de domínio (`domain/errors.py`). Não conhece HTTP nem banco.
- `persistence/` tem o engine do SQLite com chaves estrangeiras, espera de 5 s por bloqueio e `BEGIN IMMEDIATE` em toda transação (`database.py`), as migrações Alembic, os modelos, os quatro repositories e `SqlAlchemyUnitOfWork`, que grava no fim do bloco `with` e desfaz se houver exceção (ADR 0002). Os repositories devolvem objetos do domínio e não fazem commit.
- `api.errors` é o único lugar que traduz exceções em status HTTP e no envelope `{"erro", "mensagem", "detalhes"?}` (ADR 0003). `api.money` converte reais em centavos na entrada, e `MoneyJSONResponse` escreve dinheiro com duas casas na saída (ADRs 0005 e 0007). `api.time` escreve instantes com −03:00 e segundos e lê os parâmetros do relatório.

## Caminho de uma requisição: `POST /pedidos`
1. `api/routes/orders.py` (`criar_pedido`) valida o corpo (`produtoId` inteiro, `acucar` de 0 a 3) e chama `PedidoService.criar`. Corpo inválido dá 400 `DADOS_INVALIDOS` antes de chegar ao serviço.
2. `PedidoService.criar` busca a receita (bebida inexistente: 404) e abre uma unidade de trabalho, que começa com `BEGIN IMMEDIATE`.
3. Dentro da transação: `atualizar_preparo` conclui um pedido vencido; o serviço lê preço e estoque; `domain.order.aceitar_pedido` confere estado, crédito e estoque, debita preço e insumos e leva a máquina a PREPARANDO pela tabela de transições.
4. O serviço grava máquina, estoque e pedido. O commit acontece no fim do bloco; qualquer exceção desfaz tudo (`test_order_rollback_on_midway_failure`).
5. A rota devolve 201 com o pedido. Uma exceção de domínio vira o status do ADR 0003 (402, 409, 503).

Os outros serviços seguem o mesmo formato. Por isso uma consulta (`GET /status`, `GET /pedidos/{id}`) também pode concluir o preparo vencido, sempre uma única vez (`test_repeated_reads_count_completion_once`).

## Regras de camadas
`tests/unit/test_architecture.py` lê cada módulo de `src/maquina_cafe` e falha se ele importar o que a sua camada não pode:

| Camada | Não pode importar |
|---|---|
| `domain` | fastapi, starlette, pydantic, sqlalchemy, alembic, `api`, `services`, `persistence` |
| `services` | fastapi, starlette, sqlalchemy, alembic, `api` |
| `persistence` | fastapi, starlette, `api`, `services` |
| `api` | sqlalchemy, alembic |
| fora das camadas (`__init__`, `config`) | fastapi, starlette, sqlalchemy, alembic |

`persistence` implementa as interfaces de `services/unit_of_work.py` por tipagem estrutural (`typing.Protocol`), sem importá-las. A camada `api` usa `persistence.runtime.Database` para não importar SQLAlchemy.

## Decisões que o código segue
| Decisão | Onde está no código | Teste que comprova |
|---|---|---|
| Pedido, débito de crédito e insumos e mudança de estado numa só transação (ADR 0002) | `services/orders.py`, `persistence/unit_of_work.py` | `test_order_rollback_on_midway_failure` |
| Cancelamento, troco e conclusão também indivisíveis | `services/orders.py`, `services/credit.py`, `services/preparation.py` | `test_cancel_rollback_on_midway_failure`, `test_change_concurrent_requests_return_credit_once`, `test_completion_is_atomic` |
| Preparo vencido atualizado antes de qualquer decisão que dependa do estado, sem contar a conclusão duas vezes | `services/preparation.py` (`atualizar_preparo`) | `test_update_is_idempotent`, `test_repeated_reads_count_completion_once` |
| Previsão de término e preço cobrado gravados no pedido | `domain/order.py`, migração `0003_order_table` | `test_restart_after_deadline_concludes_once`, `test_order_keeps_charged_price`, `test_price_update_and_snapshot` |
| Concorrência testada com conexões independentes | `persistence/database.py` (`BEGIN IMMEDIATE`), índice `ux_pedido_um_em_preparo` | `test_order_atomicity_and_concurrency` |
| Relógio substituível; testes sem `sleep` | `services/clock.py`; `FakeClock` em `tests/conftest.py` | `test_get_order_status_follows_clock`, `test_protected_route_accepts_token_until_it_expires` |

Padrões: Repository e Unit of Work aplicados (ADR 0002); enum mais tabela de transições no lugar do padrão State (ADR 0008); Strategy e Factory não aplicados, porque não há variação real. Problema, benefícios e custos de cada decisão estão no [documento de projeto](documento-de-projeto.md), seção 2.

## Página de demonstração (`/demo/`, #33)
Atualizado em 12/12/2026 (PR #88).

```mermaid
flowchart LR
  Navegador["Navegador: /demo/"] -->|"GET index.html, app.js, style.css"| Static["StaticFiles em create_app"]
  Navegador -->|"fetch JSON, mesma origem"| Rotas["Rotas da API: /produtos, /status, /credito, /troco, /pedidos, /operador/*"]
  Rotas --> Servicos["services / domain / persistence"]
```

- A página é um cliente estático, em HTML, CSS e JavaScript sem framework e sem etapa de build. Os arquivos ficam em `src/maquina_cafe/api/static/demo/`, entram no pacote por `package-data`, e a etapa "Pacote" da CI confere isso.
- `create_app` monta `StaticFiles(directory=DEMO_DIR, html=True)` em `/demo` só se a pasta existir. Sem a pasta, a API sobe igual (`test_app_starts_without_demo_folder`). `GET /demo` redireciona (307) para `/demo/`.
- Serve só para visualizar: a página chama as mesmas rotas que o Swagger e o Postman, mostra as respostas e não contém regra de negócio. Os testes estruturais de `tests/integration/test_demo_page.py` conferem que toda rota usada existe no OpenAPI, que `app.js` não tem números de regra do PDF e que texto da API só entra como texto.
- O JavaScript não entra na medição de cobertura do Python. O comportamento no navegador é conferido por um roteiro manual em Chrome headless, descrito no PR.

## Histórico
A versão de 14/10/2026 ("Arquitetura planejada") e as atualizações de 29 e 30/11 estão no histórico do arquivo (`git log -p docs/arquitetura.md`). Tudo o que elas planejavam está implementado e descrito acima.
