# Documento de projeto (E04) — rascunho

Entrega E04 do PDF: decisão sobre padrões de projeto (problema identificado, padrão considerado, benefícios e custos, ou justificativa para não aplicá-lo) e um diagrama simples de classes ou componentes, de no máximo uma página, coerente com o código entregue. Issue: [#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34) "Documento de projeto e diagrama (E04)".

**Status: primeiro rascunho completo, 30/11/2026.** Descreve o código em `main`, o código em PR e o que as specs da onda 2 planejam. Cada item diz em qual dos três estados está. Antes da entrega (09/12), o diagrama precisa ser conferido contra o código final e os itens "planejado" removidos ou confirmados.

## 1. Arquitetura em camadas
O PDF (seção 3) pede pelo menos três responsabilidades separadas. O código segue quatro camadas em `src/maquina_cafe/`, e `tests/unit/test_architecture.py` falha se uma camada importar o que não pode ([arquitetura](arquitetura.md)).

| Camada | Responsabilidade | Não pode importar |
|---|---|---|
| `api/` | Rotas FastAPI: validam formato, chamam um serviço, traduzem exceções em HTTP (ADR 0003), escrevem dinheiro com duas casas (ADR 0007) | SQLAlchemy, Alembic |
| `services/` | Coordenam uma operação: abrem a unidade de trabalho, atualizam o preparo vencido, chamam as regras do domínio, gravam | FastAPI, SQLAlchemy, `api` |
| `domain/` | Regras RN01–RN12 como funções puras sobre objetos imutáveis (`Maquina`, `Pedido`, `Receita`) e as exceções de domínio | FastAPI, Pydantic, SQLAlchemy, outras camadas |
| `persistence/` | Conexão SQLite, migrações Alembic, repositories e unidade de trabalho | FastAPI, `api`, `services` (exceto as interfaces) |

## 2. Padrões de projeto
### 2.1 Repository e Unit of Work — **aplicados** ([ADR 0002](adr/0002-persistencia-e-atomicidade.md))
**Problema.** Aceitar um pedido muda quatro coisas: crédito, estoque, estado da máquina e a tabela de pedidos (RN03). Se uma gravação falhar no meio, nenhuma pode ficar. Ao mesmo tempo, o PDF proíbe regra de negócio misturada com acesso ao banco.

**Como o padrão resolve.** Cada repository (`maquina`, `estoque`, `precos`, `pedidos`) traduz linhas do banco em objetos do domínio e de volta. A unidade de trabalho é um bloco `with` que abre uma transação SQLite com `BEGIN IMMEDIATE`, entrega os repositories e faz `COMMIT` no fim ou `ROLLBACK` se houver exceção. Os serviços dependem só de interfaces (`typing.Protocol` em `services/unit_of_work.py`), sem SQLAlchemy.

**Benefícios.** Atomicidade com um único ponto de controle; regras testáveis com repositories em memória; troca de banco limitada a `persistence/`.

**Custos.** Uma interface e uma implementação por repository; um tipo do domínio para cada linha. O `BEGIN IMMEDIATE` serializa todas as operações, o que basta para uma máquina com um cliente por vez, mas não escalaria para muitos clientes simultâneos.

**Situação.** Conexão, migração inicial e inicialização em PR (#41, [P04] parte 1); unidade de trabalho e repositories na [P04] parte 3.

### 2.2 State — **considerado, não aplicado**; enum + tabela de transições ([ADR 0008](adr/0008-controle-de-estados.md), proposto)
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

**Situação.** Planejado (spec da [P09], PR #42).

### 2.3 Strategy — **considerado, não aplicado**
**Problema candidato.** O PDF cita Strategy "para diferentes políticas de cálculo". O único cálculo com política seria o preço.

**Por que não.** Há uma única política: preço fixo por bebida, alterado pelo operador (RN10). Não há desconto, preço por horário nem forma de pagamento alternativa. Uma interface de estratégia com uma única implementação seria código sem uso. O preço vigente é lido do banco e gravado no pedido (D-4b).

### 2.4 Factory — **considerado para o domínio, não aplicado**; fábrica da aplicação usada
**Domínio.** Pedidos, receitas e máquinas não têm variações de criação: uma `Receita` por bebida, constantes no código, e um único tipo de `Pedido`. Construtores de `dataclass` bastam.

**Aplicação.** `api.app.create_app(settings, *, clock)` monta a aplicação FastAPI a partir da configuração e do relógio. É a forma recomendada pelo FastAPI e pelo uvicorn (`--factory`) e permite que cada teste crie uma aplicação com banco temporário e relógio falso. Não é o padrão Factory dos livros de padrões, e o documento final não o apresenta como tal. **Situação:** em `main` (#2) e com o relógio em PR (#40).

### 2.5 Relógio injetado (decisão de projeto, não padrão do catálogo)
**Problema.** O preparo dura de 5 a 12 segundos e o token, 1 hora. Testar isso com o relógio real deixaria os testes lentos e instáveis (ADR 0006).

**Decisão.** Serviços e API leem a hora só por um `Clock` (`services/clock.py`); os testes usam um relógio falso que só anda quando o teste manda. Nenhum teste usa `sleep`. **Situação:** em PR (#40).

## 3. Diagrama de componentes (uma página)
Legenda: verde = em `main`; amarelo = em PR; branco = planejado nas specs da onda 2.

```mermaid
flowchart TB
  subgraph api["api/ (controllers)"]
    App["create_app(settings, clock)"]
    Errors["errors: ERROR_MAP, handlers"]
    Money["money: ReaisEntrada, ReaisSaida"]
    Auth["auth: TokenService"]
    Routes["routes: products, credit, orders, login, maintenance"]
  end
  subgraph services["services/"]
    Clock["clock: Clock, SystemClock"]
    UowP["unit_of_work: UnitOfWork (Protocol)"]
    Prep["preparation: atualizar_preparo"]
    Svc["CardapioService, CreditoService, PedidoService, ManutencaoService"]
  end
  subgraph domain["domain/"]
    DErr["errors: DomainError e subclasses"]
    Machine["machine: Maquina, EstadoMaquina"]
    Stock["stock: ItemEstoque, CAPACIDADES"]
    State["state: TRANSICOES, transicionar"]
    Rules["catalog, credit, guards, order, maintenance"]
  end
  subgraph persistence["persistence/"]
    Engine["database: create_engine_from"]
    Init["initialization: initialize_database"]
    Mig["migrations 0001, 0002, 0003"]
    Repos["SqlAlchemyUnitOfWork e repositories"]
  end
  DB[("SQLite")]

  App --> Errors
  App --> Routes
  Routes --> Money
  Routes --> Auth
  Routes --> Svc
  Svc --> Prep
  Svc --> UowP
  Svc --> Rules
  Prep --> State
  Rules --> State
  Rules --> Machine
  Rules --> Stock
  Rules --> DErr
  Errors --> DErr
  Repos -. implementa .-> UowP
  Repos --> Machine
  Init --> Mig
  Init --> Engine
  Repos --> Engine
  Engine --> DB

  classDef main fill:#d4edda,stroke:#2e7d32
  classDef pr fill:#fff3cd,stroke:#b8860b
  class App,Errors,Money,DErr main
  class Auth,Clock,Machine,Stock,Engine,Init,Mig pr
```

## 4. Coerência com o código (conferir antes da entrega)
| Componente | Situação em 30/11/2026 | Onde |
|---|---|---|
| `create_app`, contrato de erros, dinheiro | em `main` | PRs #29 e #32 |
| `Settings` do operador, `Clock`, `TokenService` | em PR | #40 ([P12] parte 1) |
| `Maquina`, `ItemEstoque`, conexão, migração `0001`, `initialize_database` | em PR | #41 ([P04] parte 1) |
| Login e `require_operator` | código pronto em branch | `feature/autenticar-operador-rotas` ([P12] parte 2) |
| Unidade de trabalho e repositories | spec | [P04] parte 3 |
| Cardápio, crédito, pedido, conclusão, cancelamento, manutenção | spec | PR #42 |
| Troco, estoque, reabastecimento, preço, limpeza, relatório | sem spec | [P08], [P06], [P14], [P16], [P15], [P17] |

## 5. Pendências para a versão final
- Aceitar ou mudar o ADR 0008 e atualizar a seção 2.2.
- Trocar as cores do diagrama pelo estado real do código em 09/12 e remover componentes que não forem implementados.
- Confirmar que o diagrama cabe em uma página impressa (PDF da entrega).
- Citar os números de teste e cobertura do [relatório de qualidade](quality-report.md) nas seções 2.1 e 2.5.
