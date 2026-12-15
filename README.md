# Máquina de Café — ESI

Back-end de uma máquina de café automática para a disciplina Engenharia de Sistemas de Informação. O objetivo é entregar software funcional, testado e documentado, com evidências de participação de todos os integrantes.

**Situação em 14/12/2026: software completo em `main`.** As 12 regras de negócio (RN01 a RN12) e as 14 rotas do PDF estão implementadas e testadas, com estoque, crédito, estado e pedidos persistidos em SQLite. A API pode ser usada pelo Swagger (`/docs`), pelo OpenAPI (`/openapi.json` e [docs/api/openapi.yaml](docs/api/openapi.yaml)), pela [coleção Postman](docs/api/postman/README.md) e, opcionalmente, pela página `/demo/`. Última CI verde de `main`: commit `3d0c2a1`, [run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676), com 674 testes (397 unitários, 277 de integração), 100% de cobertura de linhas (1437/1437) e de ramos (168/168), Ruff sem erros, Radon com complexidade média A (1,79) e MI A nos 56 módulos, e fumaça com `uvicorn` OK ([relatório de qualidade](docs/quality-report.md)). O que ainda falta para a entrega está em [Pendências da entrega](#pendências-da-entrega). Situação detalhada em [CONTEXT](docs/CONTEXT.md#estado-atual) e mudanças no [CHANGELOG](CHANGELOG.md). A especificação oficial é [ESI - projeto maquina-cafe.pdf](ESI%20-%20projeto%20maquina-cafe.pdf). O PDF não exige interface gráfica nem hardware; a página `/demo/` é um cliente opcional da API (#33).

## Equipe
| Integrante (ordem alfabética) | Papel | GitHub | Evidência |
|---|---|---|---|
| Bruno de Andrade Gama Kraker | Revisão e aprovação de PRs; verificação dos comandos de Windows do README ([#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72)) | BrunoKraker | [PRs revisados](https://github.com/romulorjr/Engenharia-de-Sistemas/pulls?q=is%3Apr+reviewed-by%3ABrunoKraker) |
| Pedro Henryk Bezerra Souza | Revisão e aprovação de PRs | pedro-henryk | [PRs revisados](https://github.com/romulorjr/Engenharia-de-Sistemas/pulls?q=is%3Apr+reviewed-by%3Apedro-henryk) |
| Rodrigo Franco de Moraes | Revisão e aprovação de PRs | rodr1gofm | [PRs revisados](https://github.com/romulorjr/Engenharia-de-Sistemas/pulls?q=is%3Apr+reviewed-by%3Arodr1gofm) |
| Rômulo Maurício Fonseca Júnior | Coordenação do projeto: decisões de produto como responsável, administração do repositório (ruleset de `main`) e solicitação das sessões do agente Kiro | romulorjr | [decisões](docs/CONTEXT.md#decisões); [configuração do GitHub](docs/configuracao-github.md) |
| Thales Iamamura | Participação registrada no histórico do repositório | t-iamamura | [PRs abertos](https://github.com/romulorjr/Engenharia-de-Sistemas/pulls?q=is%3Apr+author%3At-iamamura) |

Contas confirmadas em 26/11/2026. Os papéis acima resumem o que o GitHub e os documentos registram em 14/12/2026; não substituem as declarações individuais. Histórico de contribuições em [contribuições](docs/contributions.md); cada integrante escreve e confirma a própria declaração em [docs/contribuicoes/](docs/contribuicoes/README.md).

## Escopo
Cinco bebidas com receitas, preços e preparo simulado; estoque e alertas; crédito e troco; pedidos e cancelamento; operador autenticado, limpeza, reposição e relatórios. Estados: PRONTA, PREPARANDO, AGUARDANDO_LIMPEZA e MANUTENCAO. Banco preserva estoque, crédito, estado e pedidos após reiniciar.

## Stack e arquitetura
Stack: Python 3.12, FastAPI, Pydantic, Uvicorn, SQLAlchemy 2.1.9, Alembic 1.20.1 e SQLite. Testes: pytest, pytest-cov e HTTPX. Qualidade: Ruff e Radon. Versões fixadas no `pyproject.toml` (só as dependências diretas, [ADR 0006](docs/adr/0006-estrategia-de-testes.md); a dependência indireta `opentelemetry-api` fica abaixo de 1.46, [#70](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/70)). Autenticação do operador: JWT HS256 com PyJWT ([ADR 0004](docs/adr/0004-autenticacao-operador-jwt.md)). A escolha está no [ADR 0001](docs/adr/0001-escolha-da-stack.md); a persistência no [ADR 0002](docs/adr/0002-persistencia-e-atomicidade.md), com transações `BEGIN IMMEDIATE` abertas e fechadas pelos serviços.

Convenções da API, decididas em 25 e 26/11/2026:
- Dinheiro: reais com duas casas no JSON (`4.50`), centavos inteiros internamente ([ADR 0005](docs/adr/0005-representacao-monetaria.md); saída no [ADR 0007](docs/adr/0007-saida-monetaria.md)).
- Erros: `{"erro": "CODIGO", "mensagem": "..."}` com o mapeamento HTTP da seção [Códigos de erro](#códigos-de-erro) ([ADR 0003](docs/adr/0003-modelo-de-erros.md)).
- Operações que alteram crédito, estoque, pedido e estado são atômicas, com as fronteiras de transação do [ADR 0002](docs/adr/0002-persistencia-e-atomicidade.md).

Controllers recebem entradas e produzem respostas; serviços coordenam regras e transações; o domínio guarda as regras; a persistência consulta e grava. Ver [arquitetura](docs/arquitetura.md). Padrões: Repository e Unit of Work aplicados; State e Strategy considerados e não aplicados, com problema, benefícios e custos no [documento de projeto](docs/documento-de-projeto.md) (E04).

## Estrutura
```text
pyproject.toml          pacote, dependências fixadas, pytest, coverage, Ruff
alembic.ini             CLI do Alembic; a URL vem de MAQUINA_CAFE_DATABASE_URL
.env.example            variáveis de ambiente documentadas
src/maquina_cafe/
  __init__.py           __version__ (lida do pyproject)
  config.py             Settings (operador, JWT_SECRET, banco, WEB_CONCURRENCY), InvalidSettingsError
  api/app.py            create_app: fábrica da aplicação, lifespan (migrações), /demo
  api/routes/           login, products, credit, orders, maintenance, stock, report (ROUTERS)
  api/dependencies.py   require_operator, get_clock, get_token_service, get_unit_of_work_factory
  api/auth.py           TokenService: JWT HS256 de 1 hora
  api/errors.py         contrato de erros: ERROR_MAP, handlers, Motivo, error_responses
  api/money.py          ReaisEntrada, ReaisSaida (reais no JSON, centavos dentro)
  api/responses.py      MoneyJSONResponse (dinheiro com duas casas)
  api/openapi.py        OpenAPI com 400 Erro no lugar do 422 padrão
  api/schemas.py        ApiModel: snake_case no Python, camelCase no JSON
  api/time.py           format_instant e parse_instant (-03:00, segundos)
  api/static/demo/      página de demonstração em /demo/: index.html, app.js, style.css (#33)
  services/             CardapioService, CreditoService, PedidoService, EstoqueService, ManutencaoService,
                        RelatorioService; preparation.py (atualizar_preparo); clock.py; unit_of_work.py (Protocols)
  domain/               catalog, credit, guards, order, maintenance, refill, report, state (tabela de transições),
                        machine, stock, money, errors (DomainError e 12 subclasses)
  persistence/          database.py (SQLite com BEGIN IMMEDIATE), initialization.py, models.py, repositories.py,
                        prices.py, orders.py, unit_of_work.py (SqlAlchemyUnitOfWork), runtime.py (Database),
                        migrations/ (0001_initial_schema, 0002_price_table, 0003_order_table)
tests/
  conftest.py           FakeClock e fixtures settings, clock e operator_env
  unit/                 domínio, serviços com unidade de trabalho em memória, configuração, token, dinheiro,
                        erros, camadas, scripts de CI, referências da documentação
  integration/          as 14 rotas, banco e migrações, concorrência, reinício, OpenAPI, Postman, /demo/
docs/
  CONTEXT.md            estado atual, decisões, bloqueios
  plano-de-projeto.md   milestones, backlog, critérios de aceite, Definition of Done
  requisitos.md         transcrição do PDF e decisões de interpretação
  rastreabilidade.md    requisito → issue → implementação → teste → documentação
  arquitetura.md        composição da aplicação, caminho de uma requisição, camadas
  documento-de-projeto.md  padrões de projeto e diagrama de componentes (E04)
  quality-report.md     relatório de qualidade (E03)
  testes/caixa-preta.md critérios de caixa-preta de RN01 a RN12
  api/openapi.yaml      contrato das 14 rotas, conferido com o OpenAPI gerado
  api/postman/          coleção Postman do fluxo completo (E02)
  entrega/checklist.md  os sete artefatos e o ensaio final (#24)
  video/roteiro.md      roteiro do vídeo (E07)
  contributions.md      histórico de contribuições (E05)
  contribuicoes/        declarações individuais (E06), uma página por integrante
  checkpoint-18-11.md   registro do checkpoint com o docente
  configuracao-github.md
  kickoff.md, contratos/, specs/wave-2/  registro da execução paralela de 30/11 (histórico)
  adr/                  README (índice), 0000-modelo, 0001–0008
.kiro/
  steering/project.md   regras do projeto para o Kiro e para a equipe
  specs/                specs por issue (requirements, design, tasks)
  hooks/                docs-guard, quality-on-save, quality-on-stop
.github/
  workflows/ci.yml      CI: job testes-e-analise
  ruleset-main.json     proteção de main (ruleset, fonte única)
  branch-protection-main.json  obsoleto (proteção clássica removida em 29/11)
  ISSUE_TEMPLATE/, PULL_REQUEST_TEMPLATE.md, repository-setup.json
scripts/
  ci/                   radon_gate.py, smoke.py, summary.py
  kiro/                 docs_guard.py, quality_check.py
  configure-github.ps1
CHANGELOG.md
LICENSE                 MIT
```

## Executar localmente
Pré-requisito: Python 3.12. Na raiz do repositório:

Linux/macOS:
```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
uvicorn maquina_cafe.api.app:create_app --factory --reload
```

Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
uvicorn maquina_cafe.api.app:create_app --factory --reload
```

Swagger em <http://127.0.0.1:8000/docs> e OpenAPI em <http://127.0.0.1:8000/openapi.json>.

**Demonstração no navegador (#33):** <http://127.0.0.1:8000/demo/>. A página é um painel de máquina de café (display de LED, teclas de bebida, moedas e cédulas, botão Troco/Cancelar e um copo que enche durante o preparo), mas é só um cliente da API: tudo o que ela mostra vem das rotas, e quem aceita ou recusa cada operação é o servidor. Se aparecer 404, a cópia local está desatualizada ou o servidor antigo ainda está no ar: atualize com `git pull`, rode `python -m pip install -e ".[dev]"` de novo e reinicie o `uvicorn`. Roteiro do exemplo do PDF, com o banco recém-criado:
1. Cédula de R$ 10 → display "Crédito: R$ 10,00". Em "Outro valor", R$ 3 → o display mostra a recusa do servidor ("Valor não aceito…", erro 400).
2. Açúcar `+` duas vezes e a tecla Cappuccino → "Preparando Cappuccino…", estado PREPARANDO, crédito R$ 3,50; o copo enche até a previsão de término.
3. Outra tecla durante o preparo → "A máquina está preparando outra bebida." (erro 409).
4. Esperar cerca de 12 s → "Cappuccino pronto!", sem recarregar a página.
5. Troco/Cancelar → "Troco: R$ 3,50".
6. Cédula de R$ 2 e a tecla Chocolate quente → "Crédito de R$ 2,00 não cobre o preço de R$ 7,00." (erro 402). Cédula de R$ 5, Chocolate quente e, antes de 12 s, Troco/Cancelar → "Pedido #2 cancelado" e o preço volta ao crédito; Troco/Cancelar de novo devolve R$ 7,00.
7. No "Painel de serviço (operador)", entrar com `OPERADOR_USUARIO` e `OPERADOR_SENHA`. O token fica só na memória da aba: recarregar a página pede login de novo.
8. Reabastecer fora da manutenção → erro 409 `ESTADO_INVALIDO`. Entrar em manutenção, reabastecer acima da capacidade → erro 422 `CAPACIDADE_EXCEDIDA`; registrar limpeza; sair da manutenção.
9. Alterar o preço de uma bebida (a tecla do cardápio muda) e consultar o relatório com `De` e `Até` no formato `2026-12-01T00:00:00`.

**Um único processo.** Execute o uvicorn sem `--workers` (ou com `--workers 1`) e sem `WEB_CONCURRENCY` maior que 1. A API aplica as migrações do banco ao iniciar (#4), e isso supõe um processo só ([ADR 0001, adendo de 29/11](docs/adr/0001-escolha-da-stack.md#adendo-de-29112026--um-único-processo)). A aplicação avisa no log quando `WEB_CONCURRENCY` > 1, mas não consegue detectar `--workers N` na linha de comando.

Configuração por variável de ambiente ([.env.example](.env.example)); a aplicação não lê arquivos `.env`. Defina as variáveis no mesmo terminal, antes do `uvicorn`:

| Variável | Obrigatória | Regra |
|---|---|---|
| `OPERADOR_USUARIO` | sim | não vazia |
| `OPERADOR_SENHA` | sim | não vazia |
| `JWT_SECRET` | sim | pelo menos 32 bytes |
| `MAQUINA_CAFE_DATABASE_URL` | não | padrão `sqlite:///maquina_cafe.db`; vazia impede a inicialização |

Sem as três obrigatórias, a API não inicia e a mensagem de erro nomeia as que faltam (#12, [ADR 0004](docs/adr/0004-autenticacao-operador-jwt.md)). Exemplo com valores de teste:

Linux/macOS:
```bash
export OPERADOR_USUARIO=operador
export OPERADOR_SENHA=troque-esta-senha
export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
```

Windows PowerShell:
```powershell
$env:OPERADOR_USUARIO = "operador"
$env:OPERADOR_SENHA = "troque-esta-senha"
$env:JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Banco de dados e migrações
O banco é um arquivo SQLite. Com a URL padrão, `maquina_cafe.db` fica na pasta onde o comando é executado. A API cria o arquivo e aplica as migrações pendentes ao iniciar; na primeira vez, a máquina fica PRONTA, sem crédito, com os seis reservatórios cheios (EST01) e com os preços do PDF. Se a pasta do banco não existir, a API não inicia e a mensagem mostra a URL. O esquema muda só por migrações Alembic em `src/maquina_cafe/persistence/migrations/versions/`: `0001_initial_schema` (máquina e reservatórios, #4), `0002_price_table` (preços, #5) e `0003_order_table` (pedidos, #9) ([contrato C-02](docs/contratos/wave-2.md#c-02--esquema-migrações-e-inicialização)). Comandos na raiz do repositório, com o ambiente ativado; eles leem só `MAQUINA_CAFE_DATABASE_URL`, sem as variáveis do operador.

Prefira `python -m alembic`: o Alembic roda pelo Python do ambiente, sem o executável `alembic.exe` de `.venv\Scripts`, e por isso funciona também quando o Windows bloqueia esse executável.

```bash
python -m alembic upgrade head                                 # aplica as migrações pendentes
python -m alembic current                                      # mostra a versão aplicada: 0003 (head)
python -m alembic revision --rev-id 0004 -m "add refill log"   # cria uma migração vazia, já formatada pelo Ruff
```

Escreva a migração à mão a partir do modelo em `persistence/models.py`, com `downgrade`, e confira que `python -m alembic upgrade head`, `python -m alembic downgrade -1` e `python -m alembic upgrade head` funcionam. O modo offline (`--sql`) não é suportado. Esses comandos foram executados em Linux em 14/12/2026, num banco novo e numa cópia descartável do repositório.

Os comandos de Linux foram executados na CI (instalação e teste de fumaça com uvicorn). Os comandos de Windows foram executados por um integrante (Bruno, 08/12/2026, Windows 11 Home, Python 3.12.7, commit `ff29082`, em pasta limpa): instalação, API e `/docs`, testes com cobertura (495 testes, 100%), fumaça, Ruff e Radon, todos sem erro. Não versionar credenciais nem o banco local.

## Testes
Comandos iguais aos da CI ([workflow](.github/workflows/ci.yml)), com o ambiente ativado:
```bash
python -m pytest --cov=src/maquina_cafe --cov-branch --cov-report=term-missing --cov-fail-under=75
python scripts/ci/smoke.py
```
- `tests/unit/` (397 testes na última CI): regras do domínio, serviços com unidade de trabalho em memória (`tests/unit/conftest.py`), configuração, token do operador, dinheiro, mapeamento de erros, scripts de CI, regras de camadas (`test_architecture.py`) e referências da documentação (`test_docs_references.py`). O `tests/conftest.py` define um relógio falso (`FakeClock`) e as variáveis de teste do operador.
- `tests/integration/` (277 testes): aplicação completa via `TestClient`, com SQLite em arquivo temporário: as 14 rotas, banco e migrações, unidade de trabalho, pedidos concorrentes, reinício e recuperação, contrato OpenAPI, coleção Postman e página `/demo/`.
- Para rodar só um arquivo, sem o limite de cobertura: `python -m pytest tests/unit/test_config.py`.

A CI falha se algum teste falhar, se nenhum teste for coletado ou se a cobertura de linhas e ramos de `maquina_cafe` ficar abaixo de 75%. Números da última medição no [relatório de qualidade](docs/quality-report.md); estratégia no [ADR 0006](docs/adr/0006-estrategia-de-testes.md); critérios de caixa-preta em [docs/testes/caixa-preta.md](docs/testes/caixa-preta.md); matriz em [rastreabilidade](docs/rastreabilidade.md).

## Análise estática
```bash
ruff check .
ruff format --check .
python scripts/ci/radon_gate.py src
```
`radon_gate.py` grava `radon-cc.txt` (`radon cc src -s -a`) e `radon-mi.txt` (`radon mi src -s`), avisa sem falhar quando uma função, método ou classe atinge complexidade de classe C (11–20) e falha com classe D ou pior (≥ 21) ou com índice de manutenibilidade abaixo da classe A. Se falhar, corrija o código apontado; os limites não são reduzidos (ADR 0006).

A CI publica os relatórios (`coverage.xml`, `pytest-junit.xml`, `radon-*.txt`, `radon-gate.json`, `pip-freeze.txt`) no artefato `relatorios-qualidade` e um resumo na página do run.

## Endpoints
As 14 rotas sugeridas pelo PDF, todas implementadas em `main` e testadas. O contrato das 14 rotas, com corpos, erros e exemplos, está em [docs/api/openapi.yaml](docs/api/openapi.yaml) (`x-status: implemented` e `x-issue` por rota; `test_openapi_contract` confere rotas, métodos e códigos de resposta com o OpenAPI gerado). Coleção Postman com o fluxo completo do PDF em [docs/api/postman/](docs/api/postman/README.md), executada na CI por `test_postman_collection.py`. Operações `/operador/*` exigem `Authorization: Bearer <token>`, exceto login, que recebe as credenciais e devolve um JWT válido por 1 hora. Valores monetários em reais com duas casas. Com a API no ar, o OpenAPI gerado fica em `/openapi.json` e o Swagger em `/docs`.

| Método | Rota | Finalidade | Situação |
|---|---|---|---|
| GET | `/produtos` | Cardápio, preço, tempo e disponibilidade (estoque para uma unidade e 1 copo; crédito e estado não contam) | implementada (#5) |
| GET | `/status` | Estado e crédito | implementada (#7) |
| POST | `/credito` | Inserir crédito (0,50; 1; 2; 5; 10; 20; saldo até R$ 50,00; só em PRONTA) | implementada (#7) |
| POST | `/troco` | Devolver todo o saldo, em qualquer estado | implementada (#8) |
| POST | `/pedidos` | Criar pedido (produto e 0 a 3 porções de açúcar); débito de preço e insumos numa transação | implementada (#9) |
| GET | `/pedidos/{id}` | Consultar pedido; CONCLUIDO a partir da previsão de término | implementada (#10) |
| POST | `/pedidos/{id}/cancelar` | Cancelar em preparo; preço volta ao crédito, ingredientes não voltam | implementada (#11) |
| POST | `/operador/login` | Obter token | implementada (#12) |
| GET | `/operador/estoque` | Estoque e alertas (`nivelBaixo` estritamente abaixo do limiar do EST01) | implementada (#6) |
| POST | `/operador/estoque/reabastecer` | Repor insumo em manutenção (`{"item", "quantidade"}`, sem passar da capacidade) | implementada (#14) |
| PUT | `/operador/produtos/{id}/preco` | Alterar preço (`{"preco": 6.75}`, maior que zero, em qualquer estado) | implementada (#16) |
| POST | `/operador/manutencao` | Entrar/sair da manutenção (`{"acao": "ENTRAR"}` ou `"SAIR"`) | implementada (#13) |
| POST | `/operador/limpeza` | Registrar limpeza (em manutenção; zera o contador de 30 preparos) | implementada (#15) |
| GET | `/operador/relatorio?from=...&to=...` | Vendas e faturamento por período; `from` e `to` obrigatórios, ISO 8601 (`2026-11-01T00:00:00`), inclusivos; sem fuso = UTC−03:00, `Z` e deslocamentos aceitos | implementada (#17) |

## Regras de negócio
As 12 regras estão implementadas e testadas. O código e os testes de cada uma estão na [matriz de rastreabilidade](docs/rastreabilidade.md), e os critérios de caixa-preta em [docs/testes/caixa-preta.md](docs/testes/caixa-preta.md).

| Regra | Resumo |
|---|---|
| RN01 | Crédito com denominações aceitas, só em PRONTA; saldo máximo de R$ 50, inserção que excede é rejeitada inteira |
| RN02 | Pedido somente PRONTA, com crédito e insumos suficientes |
| RN03 | Debitar preço e insumos na aceitação; conservar saldo restante |
| RN04 | Preparar pelo tempo da receita; concluir e atualizar estado |
| RN05 | Cancelar apenas em preparo; devolver valor, sem repor ingredientes |
| RN06 | Devolver todo crédito restante como troco, a qualquer momento |
| RN07 | Exigir limpeza após 30 preparos concluídos |
| RN08 | Controlar entrada/saída de manutenção e limpeza pendente |
| RN09 | Reabastecer apenas em manutenção, respeitando capacidades |
| RN10 | Alterar preço positivo; informar disponibilidade no cardápio |
| RN11 | Autenticar operador por JWT de 1 hora, com credenciais e segredo em ambiente |
| RN12 | Relatório por período (`from`/`to` inclusivos), total e por bebida; excluir cancelados |

Tabelas de receitas, capacidades, [decisões de interpretação](docs/requisitos.md#decisões-de-interpretação-25112026) e questões em aberto: [requisitos](docs/requisitos.md).

## Códigos de erro
Contrato implementado na #18 (PR #32), conforme o [ADR 0003](docs/adr/0003-modelo-de-erros.md) e o adendo de 29/11; cada rota do PDF documenta no OpenAPI os códigos que devolve. Todo erro tem o corpo `{"erro": "CODIGO", "mensagem": "..."}`. Erros de validação trazem também `detalhes`, uma lista de `{"campo": "...", "motivo": "CODIGO"}` com motivos de uma lista fechada (ex.: `CAMPO_OBRIGATORIO`, `CASAS_DECIMAIS`). 503 é usado só para chamadas do cliente com a máquina indisponível; o operador no estado errado recebe 409.

| HTTP | `erro` | Quando |
|---|---|---|
| 400 | `DADOS_INVALIDOS` | Açúcar fora de 0–3, valor de crédito não aceito, mais de duas casas decimais, preço ≤ 0, campo ausente, `from`/`to` ausente ou inválido |
| 400 | `LIMITE_CREDITO_EXCEDIDO` | Inserção levaria o crédito acima de R$ 50,00; rejeitada inteira, saldo inalterado |
| 400 | `DADOS_INVALIDOS` com `detalhes` | Erro de validação da requisição: um item `{campo, motivo}` por problema |
| 401 | `NAO_AUTORIZADO` | Token do operador ausente, inválido ou expirado; resposta com `WWW-Authenticate: Bearer` |
| 401 | `CREDENCIAIS_INVALIDAS` | Login com usuário ou senha errados; resposta com `WWW-Authenticate: Bearer` |
| 402 | `CREDITO_INSUFICIENTE` | Crédito não cobre o preço |
| 404 | `PRODUTO_NAO_ENCONTRADO` / `PEDIDO_NAO_ENCONTRADO` | Bebida ou pedido inexistente |
| 404 | `NAO_ENCONTRADO` | Rota inexistente |
| 405 | `METODO_NAO_PERMITIDO` | Método HTTP não aceito pela rota (cabeçalho `Allow` informa os aceitos) |
| 409 | `MAQUINA_OCUPADA` | Pedido ou crédito com a máquina PREPARANDO |
| 409 | `ESTOQUE_INSUFICIENTE` | Falta ingrediente, açúcar ou copo |
| 409 | `ESTADO_INVALIDO` | Operador: reabastecer ou limpar fora de MANUTENCAO; entrar em manutenção fora de PRONTA/AGUARDANDO_LIMPEZA; sair sem estar em MANUTENCAO |
| 409 | `PEDIDO_NAO_CANCELAVEL` | Cancelar pedido CONCLUIDO ou CANCELADO |
| 422 | `CAPACIDADE_EXCEDIDA` | Reabastecimento acima da capacidade |
| 500 | `ERRO_INTERNO` | Erro não previsto; mensagem genérica, sem detalhes internos no corpo (detalhes só no log) |
| outro | `ERRO_HTTP` | Status HTTP de erro lançado pelo próprio framework que não seja 404 nem 405; mantém status e cabeçalhos |
| 503 | `MAQUINA_EM_MANUTENCAO` / `LIMPEZA_PENDENTE` | Pedido ou crédito com a máquina em MANUTENCAO ou AGUARDANDO_LIMPEZA |

## Cronograma e entregas
Replanejamento aprovado em 25/11/2026; milestones no GitHub. As Fases 1–6 de outubro ficam como registro histórico no [plano](docs/plano-de-projeto.md).

| Milestone | Vencimento | Issues | Resultado planejado | Situação em 14/12/2026 |
|---|---|---|---|---|
| M1 – Base técnica | 27/11/2026 | #1, #2, #3, #27, #31 | Aplicação inicia; CI com testes, cobertura, Ruff e Radon. #4 e #18 foram para M2 em 28/11 ([#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31)) | #2 e #3 fechadas em 29/11 ([#29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29)), #27 em 29/11 e #31 em 30/11; #1 (governança) continua aberta até a entrega |
| M2 – Fluxo do cliente | 01/12/2026 | #4, #18, #5, #7, #8, #9, #10, #11 | Banco e contrato de erro; exemplo do PDF (cappuccino, R$ 10,00, troco R$ 3,50) em teste e no Swagger | Todas fechadas, com #36 e #37; as últimas em 09/12 ([#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) e [#78](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/78)) |
| M3 – Operador e manutenção | 03/12/2026 | #6, #12, #13, #14, #15, #16, #17, #19 | Rotas do operador com JWT, limpeza, reposição, relatório, recuperação após reinício; congelamento de funcionalidades | Todas fechadas; a última em 09/12 ([#79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79)) |
| M4 – Qualidade e documentação | 06/12/2026 | #20, #21 | Relatório de qualidade, documento de projeto, OpenAPI e Postman | #20, #21 e #34 fechadas em 09/12; #30 adiada pela decisão de 28/11 |
| M5 – Entrega | 09/12/2026 | #23, #24, #33 | Declarações, vídeo, ensaio em ambiente limpo e release; interface web de demonstração (extra, bloqueada até o fluxo do cliente) | #33 fechada em 09/12, com o painel final no [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) (12/12); #23, #24 e #35 abertas ([Pendências da entrega](#pendências-da-entrega)) |

**Checkpoint: realizado em 18/11/2026 ([registro](docs/checkpoint-18-11.md)). Prazo de entrega do PDF: 09/12/2026.** O [plano](docs/plano-de-projeto.md) detalha backlog, critérios de aceite, linha de corte, riscos e as sete entregas: repositório, API, relatório de qualidade, documento de projeto, histórico de contribuições, declarações individuais e vídeo. Re-escopo de milestone exige uma issue nova.

## Pendências da entrega
Situação em 14/12/2026. Nenhuma depende de código.
- **Vídeo (E07, [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35)):** gravar pelo [roteiro](docs/video/roteiro.md) e pôr o link público aqui e no [checklist](docs/entrega/checklist.md). O repositório ainda não tem link de vídeo.
- **Declarações individuais (E06, [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23)):** cada integrante escreve e confirma a própria página em [docs/contribuicoes/](docs/contribuicoes/README.md).
- **Histórico de contribuições (E05):** o GitHub guarda commits, PRs e revisões; a equipe completa o [registro de contribuições](docs/contributions.md).
- **Auditoria final ([#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24)):** ensaio em pasta limpa e revisão dos sete artefatos pelo [checklist](docs/entrega/checklist.md). Não há release no GitHub nem tag de versão (a única tag é `archive/develop`); número de versão e release dependem de decisão do responsável.
- **Dívida técnica:** [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) (aviso de depreciação do `TestClient`) adiada pela decisão de 28/11/2026.

## Contribuir
Leia [contexto](docs/CONTEXT.md) e [plano](docs/plano-de-projeto.md). Trabalhe em branch vinculada à issue, com Conventional Commits e PR revisado por outro integrante. Vincule requisito → issue → teste. Testes, cobertura e análise estática rodam a cada PR e push em `main` pela CI (job `testes-e-analise`).

### Branching
- `main` é a única branch de longa duração. Não há `develop` (arquivada em 25/11/2026 como a tag `archive/develop`).
- Crie a branch a partir de `main` atualizada, com um resumo do título da issue: `feature/<resumo>`, `fix/<resumo>`, `docs/<resumo>` ou `test/<resumo>`. Exemplo: `git switch main && git pull && git switch -c feature/inserir-credito`. Nome sugerido para cada issue e estratégia de início em [docs/kickoff.md](docs/kickoff.md).
- Abra PR para `main` usando o template. `main` é protegida pelo ruleset "Proteção da Main" desde 29/11/2026 ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27)): sem push direto, nem de administrador; PR com 1 aprovação de outro integrante; conversas resolvidas; check `testes-e-analise` verde com a branch atualizada; sem force push nem exclusão. Fonte única: `.github/ruleset-main.json`.
- Commits no padrão Conventional Commits, em inglês, com `Refs #n` no rodapé. Nomes do domínio em português e termos técnicos em inglês: ver [Nomenclatura](docs/CONTEXT.md#nomenclatura-naming).

[Configuração do GitHub](docs/configuracao-github.md): milestones M1–M5 (25/11/2026), proteção de `main` por ruleset e labels (29/11/2026), com o comando de verificação.

### Documentação obrigatória em cada PR
Regras completas em [.kiro/steering/project.md](.kiro/steering/project.md). Todo PR atualiza, quando afetados: este README, [CONTEXT](docs/CONTEXT.md), [plano](docs/plano-de-projeto.md) e [matriz](docs/rastreabilidade.md), [CHANGELOG](CHANGELOG.md), [ADRs](docs/adr/README.md), OpenAPI/Postman, testes, [diagrama](docs/arquitetura.md), [relatório de qualidade](docs/quality-report.md) e [contribuições](docs/contributions.md). Funcionalidades e refatorações têm spec em `.kiro/specs/<issue>-<resumo>/` (requirements, design, tasks).

### Hooks do Kiro
Versionados em `.kiro/hooks/` e ativados ao abrir a pasta do repositório como raiz do workspace no Kiro. Os comandos rodam na raiz do repositório e também podem ser executados à mão:

| Hook | Gatilho | Comando | Efeito |
|---|---|---|---|
| docs-guard | fim do turno do agente (Stop) | `python scripts/kiro/docs_guard.py` | Falha se `src/` ou `tests/` mudaram na branch sem `CHANGELOG.md` e `docs/CONTEXT.md` |
| quality-on-save | arquivo `.py` salvo em `src/` ou `tests/` (Kiro IDE/CLI) | `python scripts/kiro/quality_check.py --lint-only` | Ruff check e format check |
| quality-on-stop | fim do turno do agente (Stop) | `python scripts/kiro/quality_check.py --if-changed` | Ruff e pytest se houver código alterado |

`quality_check.py` só verifica quando há `pyproject.toml` na pasta (existe desde a #2). Gatilhos de arquivo não rodam no Kiro Web; os gatilhos Stop rodam no IDE, CLI e Web.

**Ativação não verificada (26/11/2026).** Não há evidência de que algum desses hooks tenha sido carregado: o Kiro lê os hooks ao iniciar a sessão e eles foram criados durante uma sessão já aberta. No Kiro Web o repositório fica em uma subpasta do workspace; executados a partir da raiz do workspace, os comandos acima não encontram os scripts e terminam com código 2, que não tem efeito em gatilhos Stop. Até a verificação ([CONTEXT, Bloqueios](docs/CONTEXT.md#bloqueios)), execute testes, lint e análise estática à mão e confie na CI (#3).

## Licença
[MIT](LICENSE), © 2026 os cinco integrantes do grupo. A licença cobre o código e a documentação produzidos pelo grupo. O arquivo `ESI - projeto maquina-cafe.pdf` é material da disciplina, de autoria dos docentes, e não é licenciado pelo grupo.
