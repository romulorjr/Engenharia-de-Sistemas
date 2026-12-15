# Documento de projeto (E04)

Entrega E04 do PDF: decisão sobre padrões de projeto (problema identificado, padrão considerado, benefícios e custos, ou justificativa para não aplicá-lo) e um diagrama simples de classes ou componentes, de no máximo uma página, coerente com o código entregue. Issue: [#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34) "Documento de projeto e diagrama (E04)".

**Status: versão final**, conferida em 14/12/2026 com o código de `main` no commit `3d0c2a1` (seção 4). As 14 rotas do PDF e as regras RN01 a RN12 estão implementadas; números de teste e de análise estática no [relatório de qualidade](quality-report.md).

## 1. Arquitetura em camadas
O PDF (seção 3) pede pelo menos três responsabilidades separadas. O código segue quatro camadas em `src/maquina_cafe/`, e `tests/unit/test_architecture.py` falha se uma camada importar o que não pode ([arquitetura](arquitetura.md)).

| Camada | Responsabilidade | Não pode importar |
|---|---|---|
| `api/` | Rotas FastAPI: validam formato, chamam um serviço, traduzem exceções em HTTP (ADR 0003), escrevem dinheiro com duas casas (ADR 0007) | SQLAlchemy, Alembic |
| `services/` | Coordenam uma operação: abrem a unidade de trabalho, atualizam o preparo vencido, chamam as regras do domínio, gravam | FastAPI, Starlette, SQLAlchemy, Alembic, `api` |
| `domain/` | Regras RN01–RN12 como funções puras sobre objetos imutáveis (`Maquina`, `Pedido`, `Receita`) e as exceções de domínio | FastAPI, Starlette, Pydantic, SQLAlchemy, Alembic, outras camadas |
| `persistence/` | Conexão SQLite, migrações Alembic, repositories e unidade de trabalho | FastAPI, Starlette, `api`, `services` (implementa as interfaces de `services/unit_of_work.py` por tipagem estrutural, sem importá-las) |

## 2. Padrões de projeto
### 2.1 Repository e Unit of Work — **aplicados** ([ADR 0002](adr/0002-persistencia-e-atomicidade.md))
**Problema.** Aceitar um pedido muda quatro coisas: crédito, estoque, estado da máquina e a tabela de pedidos (RN03). Se uma gravação falhar no meio, nenhuma pode ficar. Ao mesmo tempo, o PDF proíbe regra de negócio misturada com acesso ao banco.

**Como o padrão resolve.** Cada repository (`maquina`, `estoque`, `precos`, `pedidos`) traduz linhas do banco em objetos do domínio e de volta. A unidade de trabalho é um bloco `with` que abre uma transação SQLite com `BEGIN IMMEDIATE`, entrega os repositories e faz `COMMIT` no fim ou `ROLLBACK` se houver exceção. Os serviços dependem só de interfaces (`typing.Protocol` em `services/unit_of_work.py`), sem SQLAlchemy.

**Benefícios.** Atomicidade com um único ponto de controle; regras testáveis com repositories em memória; troca de banco limitada a `persistence/`.

**Custos.** Uma interface e uma implementação por repository; um tipo do domínio para cada linha. O `BEGIN IMMEDIATE` serializa todas as operações, o que basta para uma máquina com um cliente por vez, mas não escalaria para muitos clientes simultâneos.

**Situação.** Implementado: `services/unit_of_work.py` (interfaces), `persistence/unit_of_work.py` e quatro repositories (máquina, estoque, preços, pedidos). Testes: commit, rollback com falha provocada, incrementos concorrentes e dois pedidos simultâneos com conexões independentes (`test_order_atomicity_and_concurrency`, que falha se o `BEGIN IMMEDIATE` for trocado por `BEGIN`).

### 2.2 State — **considerado, não aplicado**; enum + tabela de transições ([ADR 0008](adr/0008-controle-de-estados.md), aceito)
**Problema.** Quatro estados e as regras RN04, RN05, RN07 e RN08 definem quando a máquina muda de estado. Cinco issues ([P09], [P10], [P11], [P13], [P15]) mudam estado; se cada uma decidir o destino à mão, as regras divergem.

**Padrão considerado.** State: uma classe por estado, cada uma com os métodos das operações. Ajuda quando cada estado tem comportamento próprio.

**Por que não.** Aqui os estados não têm comportamento próprio: em cada estado, uma operação só é permitida (com um destino) ou recusada (com um erro). Uma tabela com sete pares `(estado, evento) → destino` diz isso inteiro, é testada de forma exaustiva (7 pares válidos, 17 inválidos) e serve de diagrama. State exigiria quatro classes e uma interface com seis métodos, a maioria "não permitido", e conversão entre texto e objeto no repository.

**Custo da alternativa.** Se surgir comportamento por estado, a tabela não basta e a decisão é revista num ADR novo.

```mermaid
stateDiagram-v2
  [*] --> PRONTA
  PRONTA --> PREPARANDO: PEDIDO_ACEITO
  PREPARANDO --> PRONTA: PREPARO_CONCLUIDO
  PREPARANDO --> AGUARDANDO_LIMPEZA: PREPARO_CONCLUIDO (30+ preparos, P15)
  PREPARANDO --> PRONTA: PEDIDO_CANCELADO
  PRONTA --> MANUTENCAO: ENTRAR_MANUTENCAO
  AGUARDANDO_LIMPEZA --> MANUTENCAO: ENTRAR_MANUTENCAO
  MANUTENCAO --> MANUTENCAO: LIMPEZA_REGISTRADA
  MANUTENCAO --> PRONTA: SAIR_MANUTENCAO
  MANUTENCAO --> AGUARDANDO_LIMPEZA: SAIR_MANUTENCAO (30+ preparos)
```

**Situação.** Implementado em `domain/state.py` e usado por aceite (#9), conclusão (#10), cancelamento (#11), manutenção (#13) e limpeza (#15). Os 24 pares estado × evento são testados (`test_transition_table`, `test_invalid_transitions_raise`).

### 2.3 Strategy — **considerado, não aplicado**
**Problema candidato.** O PDF cita Strategy "para diferentes políticas de cálculo". O único cálculo com política seria o preço.

**Por que não.** Há uma única política: preço fixo por bebida, alterado pelo operador (RN10). Não há desconto, preço por horário nem forma de pagamento alternativa. Uma interface de estratégia com uma única implementação seria código sem uso. O preço vigente é lido do banco e gravado no pedido (D-4b).

### 2.4 Factory — **considerado para o domínio, não aplicado**; fábrica da aplicação usada
**Domínio.** Pedidos, receitas e máquinas não têm variações de criação: uma `Receita` por bebida, constantes no código, e um único tipo de `Pedido`. Construtores de `dataclass` bastam.

**Aplicação.** `api.app.create_app(settings, *, clock)` monta a aplicação FastAPI a partir da configuração e do relógio. É a forma recomendada pelo FastAPI e pelo uvicorn (`--factory`) e permite que cada teste crie uma aplicação com banco temporário e relógio falso. Não é o padrão Factory dos livros de padrões, e o documento final não o apresenta como tal. **Situação:** em `main` (#2, #40).

### 2.5 Relógio injetado (decisão de projeto, não padrão do catálogo)
**Problema.** O preparo dura de 5 a 12 segundos e o token, 1 hora. Testar isso com o relógio real deixaria os testes lentos e instáveis (ADR 0006).

**Decisão.** Serviços e API leem a hora só por um `Clock` (`services/clock.py`); os testes usam um relógio falso que só anda quando o teste manda. Nenhum teste usa `sleep`. **Situação:** em `main` (#40); usado nos testes de preparo, cancelamento, token e relatório.

## 3. Diagrama de componentes (uma página)
```mermaid
flowchart TB
  subgraph api["api/ (controllers)"]
    App["create_app(settings, clock)"]
    Routes["routes: products, credit, orders, login, maintenance, stock, report"]
    Deps["dependencies: require_operator, get_clock, get_unit_of_work_factory"]
    Errors["errors: ERROR_MAP, handlers"]
    Money["money: ReaisEntrada, ReaisSaida"]
    Auth["auth: TokenService"]
    Demo["static/demo: página /demo/ (StaticFiles)"]
  end
  subgraph services["services/"]
    Svc["CardapioService, CreditoService, PedidoService, ManutencaoService, EstoqueService, RelatorioService"]
    Prep["preparation: atualizar_preparo"]
    UowP["unit_of_work: UnitOfWork e repositories (Protocol)"]
    Clock["clock: Clock"]
  end
  subgraph domain["domain/"]
    State["state: TRANSICOES, transicionar"]
    Rules["catalog, credit, guards, order, maintenance, refill, report"]
    Machine["machine, stock: Maquina, ItemEstoque, CAPACIDADES"]
    DErr["errors: DomainError e subclasses"]
  end
  subgraph persistence["persistence/"]
    Db["runtime: Database"]
    Repos["SqlAlchemyUnitOfWork e repositories"]
    Mig["migrations 0001, 0002, 0003"]
  end
  SQLite[("SQLite")]

  App --> Routes --> Svc
  App --> Demo
  Routes --> Deps --> Auth
  App --> Errors --> DErr
  Routes --> Money
  Svc --> Prep --> State
  Svc --> Rules --> State
  Rules --> Machine
  Rules --> DErr
  Svc --> UowP
  Svc --> Clock
  App --> Db --> Mig
  Db --> Repos
  Repos -. implementa .-> UowP
  Repos --> SQLite
  Mig --> SQLite
```

Setas: "usa". A linha pontilhada liga a implementação à interface. O domínio não importa nenhuma outra camada; `tests/unit/test_architecture.py` falha se isso mudar. A página `/demo/` só chama as rotas da API pelo navegador ([arquitetura](arquitetura.md#página-de-demonstração-demo-33)).

## 4. Coerência com o código
Conferido em 14/12/2026 com `main` no commit `3d0c2a1`: todos os arquivos abaixo existem e definem os componentes do diagrama.

| Componente do diagrama | Arquivos | Issue |
|---|---|---|
| `create_app`, erros, dinheiro | `api/app.py`, `api/errors.py`, `api/money.py`, `api/responses.py`, `api/openapi.py` | #2, #18 |
| `TokenService`, `require_operator` | `api/auth.py`, `api/dependencies.py`, `api/routes/login.py` | #12 |
| `Clock` | `services/clock.py` | #12 |
| Rotas | `api/routes/products.py`, `credit.py`, `orders.py`, `maintenance.py`, `stock.py`, `report.py` | #5 a #17 |
| Serviços | `services/catalog.py`, `credit.py`, `orders.py`, `preparation.py`, `maintenance.py`, `stock.py`, `report.py` | #5 a #17 |
| Unidade de trabalho | `services/unit_of_work.py`, `persistence/unit_of_work.py`, `persistence/repositories.py`, `prices.py`, `orders.py` | #4, #5, #9 |
| Tabela de transições | `domain/state.py` | #9, #15 |
| Regras | `domain/catalog.py`, `credit.py`, `guards.py`, `order.py`, `maintenance.py`, `refill.py`, `report.py` | #5 a #17 |
| Banco e migrações | `persistence/database.py`, `runtime.py`, `initialization.py`, `models.py`, `migrations/versions/0001` a `0003` | #4, #5, #9 |
| Página `/demo/` | `api/static/demo/index.html`, `app.js`, `style.css`; montagem em `api/app.py` | #33 |

## 5. Verificação final
- Tabela da seção 4: conferida em 14/12/2026 com `main` no commit `3d0c2a1`.
- Testes e análise estática no mesmo código, CI de `main` ([run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676)): 674 testes (397 unitários e 277 de integração), 100% de linhas (1437/1437) e de ramos (168/168), complexidade média A (1,79), MI A nos 56 módulos ([relatório de qualidade](quality-report.md)).
- Tamanho do diagrama: não conferido no papel. O repositório não guarda o PDF da entrega; quem gerar o PDF confere se a seção 3 cabe em uma página.
