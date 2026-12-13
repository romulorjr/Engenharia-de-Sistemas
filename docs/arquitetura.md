# Arquitetura

Status: atualizado em 30/11/2026 com o código de #18, #4 (partes 1 e 2) e #12. A parte "Implementado" descreve o código atual; a parte "Planejado" orienta as próximas issues e deve virar código ou ser corrigida.

> Diagrama de componentes do código final: [documento de projeto](documento-de-projeto.md), seção 3. Esta página guarda o histórico da arquitetura e a descrição da página de demonstração abaixo.

## Implementado (#2, #3, #18, #4 partes 1 e 2, #12)
Atualizado em 29/11/2026 com o código da #18 (PR #32) e em 30/11/2026 com a #4 (PRs #41 e #45) e a #12 (PR #40 e este).

```mermaid
flowchart LR
  Uvicorn["uvicorn --factory"] --> CreateApp["api.app.create_app(settings, clock)"]
  TestClient["TestClient (testes)"] --> CreateApp
  CreateApp --> FastAPI["FastAPI: /docs, /openapi.json"]
  CreateApp --> Settings["config.Settings"]
  Settings -- "from_env()" --> Env[("MAQUINA_CAFE_DATABASE_URL")]
  CreateApp --> Handlers["api.errors: register_error_handlers, ERROR_MAP"]
  CreateApp --> Resp["api.responses.MoneyJSONResponse (padrão)"]
  CreateApp --> OpenAPI["api.openapi.install_openapi"]
  Handlers --> DomainErr["domain.errors: DomainError e subclasses"]
  Handlers --> Resp
  Money["api.money: ReaisEntrada, ReaisSaida"] --> Handlers
  DomainErr --> Brl["domain.money.format_brl"]
  CreateApp --> Routers["api.routes.ROUTERS: login"]
  Routers --> Tokens["api.auth.TokenService"]
  CreateApp --> Clock["services.clock.Clock (app.state.clock)"]
  Tokens --> Clock
  Deps["api.dependencies: require_operator, get_clock"] --> Tokens
  Handlers --> Auth401["401 NAO_AUTORIZADO / CREDENCIAIS_INVALIDAS"]
  CreateApp -- "lifespan" --> Db["persistence.runtime.Database"]
  Db --> Init
  Db -- "app.state.unit_of_work_factory" --> Uow["persistence.unit_of_work.SqlAlchemyUnitOfWork"]
  Uow -. "implementa" .-> UowP["services.unit_of_work.UnitOfWork (Protocol)"]
  Uow --> Repos["repositories: maquina, estoque"]
  Repos --> Engine
  Init["persistence.initialization.initialize_database(engine)"] --> Engine["persistence.database.create_engine_from(url)"]
  Init --> Mig["Alembic: migrations/env.py, versions/0001_initial_schema"]
  Engine --> Banco[("SQLite: maquina, reservatorio")]
  Mig --> Banco
  Mig -. "carga conferida por teste" .-> Stock["domain.stock.CAPACIDADES"]
```

- `api.app.create_app` é o ponto de composição: recebe `Settings` (ou lê do ambiente), define `MoneyJSONResponse` como resposta padrão, registra os tradutores de exceção e o OpenAPI ajustado. As próximas issues registram aqui routers e a unidade de trabalho (#4).
- `domain.errors` define as exceções que os serviços vão lançar; `api.errors` é o único lugar que as traduz para status e `erro` (ADR 0003). O domínio não conhece HTTP.
- `api.money` converte reais (JSON) em centavos na entrada e centavos em reais na saída; `MoneyJSONResponse` escreve todo `float` com duas casas (ADR 0007).
- `config.Settings` é imutável; `InvalidSettingsError` impede a inicialização com variável vazia ou sem `OPERADOR_USUARIO`, `OPERADOR_SENHA` e `JWT_SECRET` (#12).
- `services.clock.Clock` é a única fonte da hora; `create_app(settings, *, clock)` guarda o relógio em `app.state.clock` e os testes passam um relógio falso (ADR 0006).
- `api.auth.TokenService` emite e confere o JWT HS256 de 1 hora (ADR 0004); `api.dependencies.require_operator` protege as rotas `/operador/*`; `api.routes.ROUTERS` lista os routers que `create_app` inclui. Cada módulo de rota recebe dependências do FastAPI e chama um serviço; regras ficam em `services`/`domain`.
- `api.schemas.ApiModel` converte nomes para camelCase no JSON; `api.time.format_instant` escreve instantes com deslocamento −03:00 e precisão de segundos (contrato C-12).
- `persistence.database.create_engine_from(url)` cria o engine do SQLite com chaves estrangeiras, espera de 5 s por bloqueio e `BEGIN IMMEDIATE` em toda transação (receita do SQLAlchemy para pysqlite, ADR 0002). `persistence.initialization.initialize_database(engine)` aplica as migrações numa única transação; a `0001` cria `maquina` e `reservatorio` e grava a carga do EST01. `create_app` monta um `persistence.runtime.Database` e, na subida (`lifespan`), chama `initialize_database`; na descida, fecha o engine. Criar a aplicação não abre o banco. A camada `api` usa `Database` para não importar SQLAlchemy.
- `services.unit_of_work` define as interfaces (`UnitOfWork`, `MaquinaRepository`, `EstoqueRepository`); `persistence.unit_of_work.SqlAlchemyUnitOfWork` abre uma sessão por bloco `with`, grava no fim e desfaz com exceção (ADR 0002). Rotas recebem a fábrica por `api.dependencies.get_unit_of_work_factory` e a passam aos serviços.
- `domain.machine` (`EstadoMaquina`, `Maquina`, `MAQUINA_INICIAL`) e `domain.stock` (`ItemEstoque`, `CAPACIDADES`) são os tipos que os repositories devolvem.
- As regras de importação entre camadas são verificadas por `tests/unit/test_architecture.py`:

| Camada | Não pode importar |
|---|---|
| `domain` | fastapi, starlette, pydantic, sqlalchemy, alembic, api, services, persistence |
| `services` | fastapi, starlette, sqlalchemy, alembic, api |
| `persistence` | fastapi, starlette, api, services |
| `api` | sqlalchemy, alembic |
| fora das camadas (`__init__`, `config`) | fastapi, starlette, sqlalchemy, alembic |


## Página de demonstração (`/demo/`, #33)
Atualizado em 10/12/2026 (PR #88).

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

## Planejado
```mermaid
flowchart LR
  Cliente[Swagger / curl / Postman] --> API[API e controllers]
  API --> Servicos[Serviços de aplicação]
  Servicos --> Dominio[Domínio e transições]
  Servicos --> Persistencia[Repositories e transações]
  Persistencia --> Banco[(SQLite)]
  Servicos --> Relogio[Relógio substituível]
```

Controllers validam entradas, traduzem erros e serializam respostas. Serviços coordenam regras e transações. Domínio contém receitas, valores e transições. Persistência controla acesso ao banco, migrações e inicialização idempotente.

Pedido, débito, consumo e estado devem ser atualizados na mesma transação ([ADR 0002](adr/0002-persistencia-e-atomicidade.md)). Cancelamento, troco e conclusão também devem ser indivisíveis. Atualizar preparo vencido antes de decisões dependentes do estado; consultas repetidas não podem incrementar novamente o contador. Persistir previsão de término e preço cobrado. Transações SQLite precisam de testes concorrentes com conexões independentes.

Padrões: Repository e unidade de trabalho decididos no ADR 0002; State versus enum/tabela de transições a decidir na #10. Não impor Strategy/Factory sem necessidade. Este documento ainda não comprova a entrega E04: o diagrama final deve refletir o código e caber em uma página.
