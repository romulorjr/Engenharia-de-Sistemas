# Changelog

Todas as mudanças relevantes deste projeto são registradas aqui.

O formato segue [Keep a Changelog 1.1.0](https://keepachangelog.com/pt-BR/1.1.0/) e o projeto adota [Versionamento Semântico](https://semver.org/lang/pt-BR/). Cada PR adiciona suas entradas em `[Unreleased]`, nas seções Added, Changed, Deprecated, Removed, Fixed ou Security, citando a issue. Na entrega, `[Unreleased]` vira uma versão com data.

## [Unreleased]

### Added
- `docs/kickoff.md`: quem pode começar o quê na onda 2, com estratégia (code now, code against contract, spec now, docs now), arquivo inicial, critério de aceite, branch e contratos de cada issue; convenções de branch e PR, uso do Kiro e rotina diária de revisão (#1).
- Registro dos sete PRs da rodada de 30/11 (#38 a #44) em `docs/contributions.md` e no CONTEXT, com a ordem de merge, os bloqueios de revisão e o risco de M2 (#1).
- Contrato de erros da API (#18): exceções de domínio em `domain/errors.py` (`DomainError` e 12 subclasses); `api/errors.py` com `ERROR_MAP`, tradutores para erros de domínio, validação (400 `DADOS_INVALIDOS` com `detalhes` `{campo, motivo}`), 404 `NAO_ENCONTRADO`, 405 `METODO_NAO_PERMITIDO` e 500 `ERRO_INTERNO` sem detalhes internos; `error_responses` para documentar os erros de cada rota (#18).
- Cardápio, parte 1 (#5, CAT01, RN10, contrato C-08): `domain/catalog.py` com `Receita`, `CARDAPIO` (cinco bebidas do PDF, ids 1 a 5), `PORCAO_ACUCAR_G`, `MAX_PORCOES_ACUCAR`, `obter_receita` (`ProdutoNaoEncontradoError`), `consumo` (receita + açúcar + 1 copo) e `disponivel` (D-Q3); testes `tests/unit/test_catalog.py` (#5).
- Cardápio, parte 2 (#5, RN10, contrato C-08): migração `0002_price_table` (tabela `preco` com os preços do PDF em centavos, `CHECK` de id 1 a 5 e preço positivo); `PrecoRepository` (interface) e `SqlAlchemyPrecoRepository`; `uow.precos`; `CardapioService.listar`; `GET /produtos` com preço do banco, tempo de preparo e `disponivel` (D-Q3); testes `test_prices.py` e `test_menu_api.py` (#5).
- Dinheiro na API (#18, ADRs 0005 e 0007): `ReaisEntrada` (reais → centavos, com motivos de recusa) e `ReaisSaida` (centavos → reais), `MoneyJSONResponse` como resposta padrão com duas casas decimais, `format_brl` para mensagens (#18).
- Crédito, parte 1 (#7, RN01, D-4a, D-4b, D-Q7, contrato C-09): `domain/credit.py` (`DENOMINACOES_CENTAVOS`, `LIMITE_CREDITO_CENTAVOS`, `inserir_credito` na ordem denominação → estado → limite, mensagem com os valores aceitos) e `domain/guards.py` (`exigir_pronta`: 409 `MAQUINA_OCUPADA`, 503 `MAQUINA_EM_MANUTENCAO` e `LIMPEZA_PENDENTE`); testes `test_credit.py` e `test_guards.py` (#7).
- Crédito, parte 2 (#7, contratos C-07 e C-15): esboço de `services/preparation.atualizar_preparo` (só lê a máquina; corpo na #10); `services/credit.py` (`CreditoService.inserir` e `status`, `StatusMaquina`); `POST /credito` (200 `{credito}`; 400, 409, 503 conforme o ADR 0003) e `GET /status` (200 `{estado, credito}`); testes `test_credit_api.py` (#7).
- Troco (#8, RN06): spec `.kiro/specs/8-devolver-troco/`; `domain/credit.devolver_troco`; `CreditoService.devolver_troco` (uma transação, em qualquer estado); `POST /troco` → 200 `{valorDevolvido, credito}` (exemplo 7 do PDF); teste de concorrência com duas solicitações simultâneas (#8).
- OpenAPI ajustado ao contrato: 400 `Erro` no lugar do 422 padrão do FastAPI, 422 declarados pelas rotas mantidos, `DetalheErro` com `motivo` em lista fechada (#18).
- Transições de estado (#9 parte 1, ADR 0008, contrato C-10): `domain/state.py` com `EventoMaquina`, `TRANSICOES` (sete pares do PDF), `transicionar` (`EstadoInvalidoError` fora da tabela; limpeza pendente leva a AGUARDANDO_LIMPEZA ao concluir ou sair da manutenção) e `estado_apos_conclusao`; testes exaustivos dos 24 pares em `tests/unit/test_state.py` (#9).
- Pedido no domínio (#9 parte 2, RN02, RN03, RN04, RN05, contrato C-11): `domain/order.py` com `StatusPedido`, `Pedido` (`concluir`, `cancelar`), `AceitePedido`, `aceitar_pedido` (estado → crédito → estoque; débito do preço e do consumo; PREPARANDO) e os instantes em segundos (`criado_em` truncado, `previsao_termino` arredondado para cima); testes `tests/unit/test_order.py` (#9).
- Pedidos no banco (#9 parte 3, ADR 0002, contrato C-11): migração `0003_order_table` (tabela `pedido` com `AUTOINCREMENT`, chave estrangeira para `preco`, `CHECK` de açúcar, preço, status e instantes, índice único parcial `ux_pedido_um_em_preparo`); `PedidoModel`; `PedidoRepository` (interface) e `SqlAlchemyPedidoRepository` (instantes UTC com fuso no domínio, sem fuso no banco); `uow.pedidos`; testes `test_orders.py` (#9).
- Pedido pela API (#9 parte 4, RN02, RN03, RN04): `PedidoService.criar` (bebida, depois numa transação estado, crédito, estoque e gravação de máquina, estoque e pedido) e `POST /pedidos` → 201 com `id`, `produto`, `acucar`, `status`, `preco`, `creditoRestante` e `previsaoTermino` (−03:00); erros 400, 402, 404, 409 e 503 na ordem do ADR 0003; teste de reversão com falha no meio da gravação (#9).
- Conclusão do preparo (#10, RN04, contratos C-07 e C-13): corpo de `atualizar_preparo` (conclui o pedido vencido uma única vez, soma 1 ao contador e devolve a máquina a PRONTA, na mesma transação da operação); `PedidoService.consultar`; `GET /pedidos/{id}` (200; 400 para id não inteiro; 404 `PEDIDO_NAO_ENCONTRADO`); unidade de trabalho em memória para testes unitários (`tests/unit/conftest.py`); fixture `em_preparo` (#10).
- Cancelamento (#11, RN05, D-4b, D-Q8): `domain/order.cancelar_pedido` (preço cobrado volta ao crédito, máquina PRONTA, estoque e contador iguais); `PedidoService.cancelar` (preparo vencido conclui antes, então o instante da previsão já é 409); `POST /pedidos/{id}/cancelar` → 200 `{id, status, valorDevolvido, credito}`; testes de corrida com a conclusão, cancelamento duplo e reversão (#11).
- Manutenção (#13, RN08, D-4f, contrato C-14): `domain/maintenance.py` (`LIMITE_PREPAROS_LIMPEZA`, `limpeza_pendente`, `entrar_manutencao`, `sair_manutencao` pela tabela de transições); `ManutencaoService`; `POST /operador/manutencao` com token (`{acao: ENTRAR|SAIR}` → `{estado}`; 401 antes da validação do corpo; 409 `ESTADO_INVALIDO`) (#13).
- Estoque do operador (#6, EST01, RN11): spec `.kiro/specs/6-consultar-estoque/`; `LIMIARES_ALERTA` e `nivel_baixo` (estritamente abaixo) em `domain/stock.py`; `services/stock.py` (`EstoqueService.consultar`, `NivelReservatorio`); `GET /operador/estoque` com token, no formato do exemplo 9 do PDF (#6).
- Reabastecimento pela API (#14 parte 2, RN09): `EstoqueService.reabastecer` (preparo vencido antes, uma transação) e `POST /operador/estoque/reabastecer` com token (`{item, quantidade}` → reservatório atualizado; 400, 401, 409 `ESTADO_INVALIDO`, 422 `CAPACIDADE_EXCEDIDA`) (#14).
- Limpeza obrigatória (#15, RN07, re-escopo #37): spec `.kiro/specs/15-registrar-limpeza/`; `estado_apos_conclusao` leva a AGUARDANDO_LIMPEZA na 30ª conclusão desde a última limpeza; `limpeza_pendente` e `LIMITE_PREPAROS_LIMPEZA` passam a `domain/machine.py` (reexportados por `domain/maintenance.py`); `registrar_limpeza`; `POST /operador/limpeza` com token (só em MANUTENCAO; zera o contador; 409 fora dela); teste do ciclo completo (#15).
- Alteração de preço (#16, RN10, D-4b, D-4f): spec `.kiro/specs/16-alterar-preco/`; `validar_preco` (maior que zero) em `domain/catalog.py`; `CardapioService.alterar_preco`; `PUT /operador/produtos/{id}/preco` com token, em qualquer estado, resposta no formato de `GET /produtos`; pedidos anteriores mantêm o preço cobrado (#16).
- Relatório por período (#17, RN12, D-4c, D-Q6): spec `.kiro/specs/17-relatorio-periodo/`; `domain/report.py` (`gerar_relatorio`, `validar_periodo`); `PedidoRepository.list_concluidos`; `api/time.parse_instant` (ISO 8601 com hora, sem fuso = −03:00, `FORMATO_INVALIDO`); `RelatorioService`; `GET /operador/relatorio?from&to` com token (só CONCLUIDO, pelo preço cobrado, limites inclusivos) (#17).
- Teste de pedidos concorrentes (#36, RN02, RN03, ADR 0002): `tests/integration/test_order_concurrency.py` com duas threads, cada uma com a própria unidade de trabalho sobre o mesmo arquivo, soltas por `threading.Barrier`, 20 rodadas, com crédito para dois e para um pedido. Conferido que o teste falha com `BEGIN` adiado no lugar de `BEGIN IMMEDIATE` (#36).
- Persistência e recuperação (#19, ENG-PERSIST, RN03, RN04): spec `.kiro/specs/19-persistencia-recuperacao/` e `tests/integration/test_restart_recovery.py` (reinício preserva status, estoque, preços e pedidos; reinício durante o preparo mantém EM_PREPARO; depois da previsão conclui uma vez, mesmo com dois reinícios; cancelamento depois do reinício restitui uma vez; falha seguida de reinício não deixa nada) (#19).
- Coleção Postman do fluxo completo (#21, E02): `docs/api/postman/maquina-cafe.postman_collection.json` (23 requisições: exemplos 1 a 9 do PDF, cancelamento e operador, com testes) e instruções; `test_postman_collection.py` roda a coleção contra a API na CI; `test_openapi_contract.py` confere as 14 rotas e os códigos de `docs/api/openapi.yaml` com o OpenAPI gerado; esquema de segurança renomeado para `bearerAuth`, como no contrato (#21).
- Critérios de caixa-preta em `docs/testes/caixa-preta.md` (#20): partições, limites e transições de RN01 a RN12 e da persistência, com 84 testes citados; `test_docs_references.py` confere que todos existem; relatório de qualidade aponta para o documento (#20).
- Documento de projeto revisado (#34, E04): padrões com a situação implementada (Repository e Unit of Work aplicados e testados com concorrência; tabela de transições do ADR 0008 aceito), diagrama de componentes com todas as rotas, serviços e repositories, tabela de coerência com os arquivos (#34).
- 173 testes novos (unitários e de integração) para a #18; cobertura continua em 100% (#18).
- Reabastecimento, parte 1 (#14, RN09): spec `.kiro/specs/14-reabastecer/` (corpo `{item, quantidade}` com a quantidade a acrescentar) e `domain/refill.py` com `reabastecer` (só em MANUTENCAO, `EstadoInvalidoError`; acima da capacidade, `CapacidadeExcedidaError` com item e números; estado antes da capacidade); testes `tests/unit/test_refill.py` (#14).
- Issues divididas em 30/11/2026: Documento de projeto e diagrama (E04) (#34, de #21), Vídeo de demonstração (E07) (#35, de #23), Testar pedidos concorrentes com conexões independentes (#36, de #9) e o re-escopo de RN07 de [P10] para [P15] (#37); linhas P29–P32 no backlog e critérios de aceite novos (#37).
- Issue #33 "Interface web de demonstração" (extra, M5, bloqueada até o fluxo do cliente); linha P28 no backlog (#33).
- Spec da interface web de demonstração (#33): `.kiro/specs/33-interface-demonstracao/` com áreas do cliente e do operador, página servida pela API em `/demo` (`StaticFiles`, mesma origem), nenhuma regra de negócio no JavaScript, token só em memória, textos da API inseridos como texto, testes estruturais e roteiro manual (#33).
- Interface web de demonstração, área do cliente (#33, tarefas 1 e 2): página em `/demo/` servida pela própria API (`StaticFiles`, só se a pasta estiver no pacote); `api/static/demo/` com `index.html`, `style.css` e `app.js` (cardápio, estado e crédito, inserir crédito, pedir, acompanhar o preparo a cada 2 s, cancelar, troco; erros com HTTP, `erro`, `mensagem` e `detalhes`); arquivos no wheel por `package-data`, conferidos na etapa "Pacote" da CI; testes estruturais em `tests/integration/test_demo_page.py` (rotas de `ROUTES` no OpenAPI, nenhum número além de 0 e do intervalo de consulta, sem `innerHTML` nem armazenamento do navegador) (#33).
- Interface web de demonstração, área do operador (#33, tarefa 3): login com o token só em memória (enviado apenas às rotas `/operador/`; resposta 401 descarta o token e volta ao login), estoque com alertas de nível baixo, entrar e sair da manutenção, limpeza, reabastecimento, preço e relatório por período; teste de rotas passa a exigir que todo caminho esteja em `ROUTES` e que toda rota declarada seja usada (#33).
- Seção "Divisão de trabalho — quadro por título" em `docs/plano-de-projeto.md`: issues abertas por título, milestone, dependências por título, tamanho e regras de negócio; regra de usar títulos como chave registrada no steering (#31).
- ADR 0007 (saída monetária no JSON): tipo `Reais` serializado como número, `MoneyJSONResponse` com duas casas, `float` só para dinheiro, teste de corpo bruto por rota; registra a limitação conhecida da entrada (#18).
- Specs da onda 2, em rascunho para aprovação, com interfaces públicas, mudanças no modelo de dados, contrato HTTP e lista exata de testes (86, um critério por teste): `.kiro/specs/5-cardapio-disponibilidade/`, `7-credito-limites/`, `9-aceitar-pedido/`, `10-concluir-preparo/`, `11-cancelar-pedido/` e `13-manutencao/`; índice em `docs/specs/wave-2/README.md` (#5, #7, #9, #10, #11, #13).
- ADR 0008 (Proposto): controle de estados com enum e tabela de transições em `domain/state.py`, sem padrão State (#9, #10).
- Adendo ao ADR 0003: `METODO_NAO_PERMITIDO` (405), `ERRO_INTERNO` (500, sem detalhes internos no corpo) e formato de `detalhes` como `{campo, motivo}` (#18).
- Adendo ao ADR 0001: execução com um único processo, por causa das migrações na inicialização, com aviso se `WEB_CONCURRENCY` > 1 (#4).
- Schema `DetalheErro` com `motivo` em lista fechada no contrato parcial `docs/api/openapi.yaml` (#18).
- Contratos da onda 2 em `docs/contratos/wave-2.md`: C-01 a C-15 com assinatura, issue dona, consumidoras, situação e risco de integração; tabela das 14 rotas com dona e corpo; arquivos alterados por mais de uma issue e como resolver o conflito (#4, #5, #7, #9, #10, #11, #12, #13).
- Verificação da proteção de `main` registrada em `docs/configuracao-github.md` e na #27 (#27).
- Roteiro do vídeo de demonstração em `docs/video/roteiro.md` (cerca de 13 minutos: arquitetura, uma regra e seu teste, suíte com cobertura, fluxo do PDF e do operador pelo Swagger, reinício) e checklist de entrega em `docs/entrega/checklist.md` (os sete artefatos com local, verificação e responsável; ensaio final em ambiente limpo) (#35, #24).
- Specs da #4 (`.kiro/specs/4-banco-inicializacao/`) e da #18 (`.kiro/specs/18-contrato-erros/`), em rascunho para revisão no PR #32; nenhum código (#4, #18).
- Issue #31 com o re-escopo de M1: #4 e #18 passam para M2 (#31).
- Seção "Andamento por issue" em `docs/CONTEXT.md`, uma linha por issue (#1).
- Rascunhos dos entregáveis: `docs/api/openapi.yaml` com as 14 rotas do PDF (`x-status: planned`, `x-issue`, `x-spec`), corpos, erros e exemplos (E02); `docs/documento-de-projeto.md`, primeiro rascunho completo com Repository/Unit of Work, State (não aplicado; ADR 0008), Strategy e Factory (não aplicados), relógio injetado, diagrama de componentes e de estados em Mermaid (E04); modelos de declaração individual em `docs/contribuicoes/` para os cinco integrantes (E06) (#21, #23, #34).
- Registro da lacuna de governança dos PRs #26 e #28 (mesclados sem revisão) em `docs/contributions.md` e `docs/configuracao-github.md`, com pedido de revisão retroativa (#1, #27).
- Comando de verificação do ruleset em `docs/configuracao-github.md`, testado contra o ruleset atual e contra `ruleset-main.json`, com os critérios para fechar a #27 (#27).
- Aplicação base instalável: `pyproject.toml` (Python ≥ 3.12, dependências diretas fixadas), pacote `maquina_cafe` com as camadas `api`, `services`, `domain` e `persistence`, `config.Settings` lido de `MAQUINA_CAFE_DATABASE_URL` (valor vazio rejeitado com `InvalidSettingsError`), fábrica `api.app.create_app` sem efeito na importação, Swagger em `/docs`, `.env.example` (#2).
- Autenticação do operador, parte 1 (#12, ADR 0004): `Settings` passa a exigir `OPERADOR_USUARIO`, `OPERADOR_SENHA` e `JWT_SECRET` (≥ 32 bytes; senha e segredo fora do `repr`); relógio injetável `services/clock.py` (`Clock`, `SystemClock`); `api/auth.py` com `TokenService` (login HS256 válido por 1 h, verificação de assinatura, `sub` e expiração pelo relógio injetado) e as exceções `AuthenticationError`, `InvalidCredentialsError`, `InvalidTokenError`; `create_app(settings, *, clock)`; dependência `pyjwt==2.15.1`. Rota de login e rotas protegidas na parte 2 (#12).
- Autenticação do operador, parte 2 (#12, ADR 0004): `POST /operador/login` (200 `{token, tipo, expiraEm}`; 401 `CREDENCIAIS_INVALIDAS`); `api/dependencies.py` com `require_operator`, `Operador`, `get_clock` e `get_token_service`; 401 `NAO_AUTORIZADO` com `WWW-Authenticate: Bearer`; `api/schemas.py` (`ApiModel`, camelCase), `api/routes/` (`ROUTERS`, `login.py`), `api/time.py` (`format_instant`, −03:00 e segundos); fixture `auth_headers`; contratos C-04, C-06 e C-12 (#12).
- Spec da #12 (`.kiro/specs/12-autenticar-operador/`) e testes `tests/unit/test_auth.py`, `FakeClock` e fixtures `clock`, `settings`, `operator_env` em `tests/conftest.py` (#12).
- Testes unitários da configuração e testes de integração da inicialização (`test_app_startup` e outros 4) (#2).
- CI no GitHub Actions (`.github/workflows/ci.yml`, job `testes-e-analise`, Python 3.12): Ruff lint e formatação, pytest com cobertura de linhas e ramos ≥ 75%, Radon (falha em CC classe D+ e MI abaixo de A, aviso em CC classe C), teste de fumaça com uvicorn, resumo do job e artefato `relatorios-qualidade` (#3).
- `scripts/ci/radon_gate.py`, `scripts/ci/smoke.py`, `scripts/ci/summary.py` e seus testes; teste de camadas `tests/unit/test_architecture.py` (#3).
- Banco, parte 1 (#4, ADR 0002): `domain/machine.py` (`EstadoMaquina`, `Maquina`, `MAQUINA_INICIAL`) e `domain/stock.py` (`ItemEstoque`, `CAPACIDADES` do EST01); `persistence/database.py` (`create_engine_from`: SQLite com chaves estrangeiras, espera de 5 s e `BEGIN IMMEDIATE`); migração Alembic `0001_initial_schema` (tabelas `maquina` e `reservatorio` com restrições de integridade e carga do EST01, com `downgrade`); `persistence/initialization.py` (`initialize_database`, idempotente); dependências `sqlalchemy==2.1.9` e `alembic==1.20.1`; testes `test_database.py`, `test_migrations.py` e `test_domain_machine_stock.py`. A aplicação ainda não abre o banco (parte 3) (#4).
- Banco, parte 3a (#4, ADR 0002, contrato C-03): interfaces `UnitOfWork`, `MaquinaRepository`, `EstoqueRepository` e `UnitOfWorkFactory` em `services/unit_of_work.py`; `SqlAlchemyUnitOfWork` (commit no fim, rollback com exceção), `SqlAlchemyMaquinaRepository` e `SqlAlchemyEstoqueRepository` (objetos do domínio, `MissingSeedError` sem a carga inicial); `persistence/runtime.Database`; testes de commit, rollback, incrementos concorrentes e conformidade com as interfaces (#4).
- Banco, parte 3b (#4, ADR 0001 adendo de 29/11): `create_app` cria o `Database`, publica `app.state.unit_of_work_factory` e `get_unit_of_work_factory`, aplica as migrações na subida (`lifespan`) e fecha o engine na descida; `DatabaseUnavailableError` com a URL quando o banco não abre; `Settings.web_concurrency` (`WEB_CONCURRENCY`) e aviso no log acima de 1; fixture `uow_factory`; teste de fumaça com banco em pasta temporária (#4).
- Banco, parte 2 (#4): CLI do Alembic (`alembic.ini` na raiz, `database_url_from_env`, `script.py.mako`, formatação da revisão nova pelo Ruff, modo offline recusado); `persistence/models.py` como `target_metadata`; `script.py.mako` em `package-data` e etapa da CI que confere as migrações dentro do wheel; testes da CLI, da inicialização simultânea e dos limites de negócio fora do banco (#4).
- Primeira medição real no relatório de qualidade: 46 testes, cobertura 100% do código atual, Radon CC média A (2,2) (#3, #20).
- `.github/ruleset-main.json` com a proteção recomendada de `main` (PR obrigatório, check `testes-e-analise` do GitHub Actions, sem bypass), a aplicar pelo administrador (#27).
- Diagrama do código implementado em `docs/arquitetura.md` (#2).
- Seção "Nomenclatura (Naming)" no steering e no CONTEXT: domínio em português; termos técnicos, módulos, testes e commits em inglês (#2).
- Specs da #2 (`.kiro/specs/2-aplicacao-base/`) e da #3 (`.kiro/specs/3-ci-qualidade/`) com requisitos, design e tarefas, aguardando aprovação; nenhum código implementado (#2, #3).
- ADR 0006 (estratégia de testes e medição de cobertura), proposto na spec da #3 e aceito em 27/11/2026 com fixação só das dependências diretas, teste de camadas obrigatório e limites do Radon com aviso em classe C (#3, #20).
- Steering do Kiro em `.kiro/steering/project.md` com propósito, fontes da verdade, arquitetura, regras de documentação, convenções de branch/commit, specs e Definition of Done (#1).
- Hooks do Kiro em `.kiro/hooks/`: `docs-guard` (Stop) exige `CHANGELOG.md` e `docs/CONTEXT.md` quando `src/` ou `tests/` mudam; `quality-on-save` (PostFileSave) executa Ruff; `quality-on-stop` (Stop) executa Ruff e pytest quando há código alterado (#1).
- Scripts multiplataforma `scripts/kiro/docs_guard.py` e `scripts/kiro/quality_check.py`, usados pelos hooks e executáveis manualmente (#1).
- Este `CHANGELOG.md` (#1).
- Índice e modelo de ADR em `docs/adr/README.md` e `docs/adr/0000-modelo.md`, com a lista de decisões que ainda precisam de ADR (#1).
- Esqueleto do relatório de qualidade em `docs/quality-report.md`, sem métricas medidas (#20).
- Registro de contribuições e declarações individuais em `docs/contributions.md`, com contas GitHub a confirmar (#23).
- Relatório de estado de 25/11/2026 em `docs/CONTEXT.md` e replanejamento M1–M5 em `docs/plano-de-projeto.md` (#1).
- Licença MIT em `LICENSE`; o PDF da disciplina não é coberto (#1).
- ADR 0002 (persistência e atomicidade, proposto: aguarda opção A ou B), ADR 0003 (modelo de erros e mapeamento HTTP), ADR 0004 (JWT do operador) e ADR 0005 (representação monetária) (#4, #12, #18).
- Seção "Decisões de interpretação (25/11/2026)" em `docs/requisitos.md` com D-4a a D-4f e novas questões Q6–Q8 (#7, #11, #12, #17, #18).
- README: seções "Códigos de erro" e "Branching"; tabela de milestones M1–M5 (#1).
- Configuração de proteção de `main` em `.github/branch-protection-main.json`, a aplicar por administrador (#27).
- Milestones M1–M5 no GitHub com as issues vinculadas; issue #27 para a proteção de `main` (#1).
- Contrato OpenAPI parcial e planejado em `docs/api/openapi.yaml`: `GET /produtos` (definição de disponibilidade D-Q3) e `GET /operador/relatorio` (`from`/`to` com e sem fuso, exemplos), envelope de erro, dinheiro e JWT (#5, #17, #21).
- Decisões D-Q3 (disponibilidade), D-Q6 (fuso e validação do período), D-Q7 (`LIMITE_CREDITO_EXCEDIDO`) e D-Q8 (`PEDIDO_NAO_CANCELAVEL`) em `docs/requisitos.md` (#5, #7, #11, #17).
- Registro do checkpoint de 18/11 em `docs/checkpoint-18-11.md` (#22).
- Seção "Como executar" em `docs/configuracao-github.md`, com pré-requisitos (GitHub CLI com papel Admin, PowerShell 7) e comandos (#27).

### Changed
- Página `/demo/` com visual de máquina de café (#33): display de LED com estado, crédito e mensagens da API; teclas de bebida geradas por `GET /produtos`; moedas e cédulas (R$ 0,50 a R$ 20) e campo de valor livre; contador de açúcar sem limite no cliente; botão Troco/Cancelar; copo que enche até a `previsaoTermino` e consulta de `GET /pedidos/{id}` a cada 2 s; painel de serviço do operador no mesmo estilo. `test_demo_page_is_served` passa a conferir o texto "Café", os elementos do painel e o redirecionamento de `/demo` para `/demo/`; `test_demo_script_has_no_business_constants`, os botões de moedas e cédulas; a suíte continua com 674 testes (#88).
- `README`: comandos de Windows (PowerShell) verificados por um integrante em pasta limpa, no Windows 11 com Python 3.12.7 (#24).
- `ERRO_HTTP` deixa de ser proposta: aprovado pelo responsável em 01/12 (README, design da #18, CONTEXT); o código e o teste não mudam (#18).
- `docs/contributions.md`: papéis da fase de revisão (Pedro, Bruno, Rodrigo e Thales revisam, testam e aprovam, sem clicar em merge; agentes abrem PRs, atualizam branches e documentam), uso do segundo agente e revisores de #32 a #56 no registro de mudanças; CONTEXT com os próximos passos dessa fase, a seção "Roteiro do Vídeo" e 674 testes com o código completo; matriz com o estado das entregas e das issues já fechadas (#23, #35).
- Roteiro do vídeo dividido entre os cinco integrantes, em 14 min 30 s (`docs/video/roteiro.md`): para cada bloco, os arquivos na tela, os comandos e as requisições com as respostas esperadas (ensaiadas em 04/12 com o código completo) e o que dizer; plano B e preparação da máquina da demonstração; resumo na seção "Roteiro do Vídeo" do CONTEXT (#35).
- Roteiro do vídeo em formato de teleprompter (`docs/video/roteiro.md`): tutorial "Como rodar a aplicação para a gravação" (instalação, variáveis de ambiente, banco zerado, Swagger em `/docs` e `/demo/`) e, em cada um dos oito blocos, "Quem fala e Tempo", "O que mostrar na tela" (arquivos e linhas conferidos no código completo) e "Fala" com o texto para ler, dimensionado a cerca de 140 palavras por minuto (#35).
- Lote 2 consolidado em `main` num PR só (#73): pedidos (`POST /pedidos`), conclusão do preparo (`GET /pedidos/{id}`), cancelamento, manutenção e estoque do operador, revisados nos PRs #63 a #67, que tinham sido mesclados nas bases empilhadas; matriz e registro de mudanças apontam os dois PRs de cada parte (#6, #9, #10, #11, #13).
- Decisões do responsável de 30/11 registradas: `GET /status` na #7, `GET /pedidos/{id}` na #10, instantes com −03:00 e segundos, `services/preparation.py`, interface web (#33) no produto final; specs da onda 2 aprovadas e ADR 0008 aceito (CONTEXT, specs, contratos, OpenAPI, plano, índice de ADRs) (#7, #10, #33).
- Branches passam a usar um resumo do título da issue, sem número (steering, README, plano); steering ganha a seção "Onda 2" sobre kickoff e contratos; CONTEXT registra o plano de execução paralela de 30/11 (#1).
- `create_app` registra o contrato de erros, a resposta padrão com dinheiro em duas casas e o OpenAPI ajustado (#18).
- ADR 0007: nota de implementação sobre os dois tipos de dinheiro (#18).
- README, arquitetura, relatório de qualidade, matriz, plano e spec da #18 com o código implementado e os números da CI (#18).
- Quadro por título revisado: [P18] removida (fechada), divisões aplicadas, tamanhos de [P10], [P15], [P21] e [P23] ajustados; critérios de [P09], [P10], [P15], [P21] e [P23] e matriz de rastreabilidade atualizados; `.github/repository-setup.json` com #34–#37 (#37).
- Specs de #4 e #18 aprovadas com as respostas do responsável de 29/11: esquema mínimo, cardápio como constantes, aviso de workers (#4); opção B da saída monetária, códigos 405/500, nomes das cinco exceções restantes, `detalhes` estruturado, teto de 10¹⁴ centavos na entrada (#18).
- ADR 0005: ponteiro para o ADR 0007, que substitui a parte de saída (#18).
- Proteção de `main`: ruleset como fonte única desde 29/11/2026, sem bypass e com o check `testes-e-analise`; proteção clássica removida; `docs/configuracao-github.md`, README, steering e CONTEXT descrevem o estado final (#27).
- Índice de ADRs: 0008 proposto; o tema "controle de estados" deixa de estar só pendente (#10).
- README: códigos 404 de rota, 405 e 500, formato de `detalhes`, regra de um único processo (#4, #18).
- Labels do plano aplicadas a todas as issues planejadas, incluindo #30 e #31 (#27).
- Nomenclatura: exceções de domínio em português com sufixo `Error`; exceções técnicas em inglês; regra N818 do Ruff mantida (CONTEXT, steering) (#18).
- Proteção de `main`: fonte única no ruleset, remoção da proteção clássica depois da confirmação; `docs/configuracao-github.md` registra o estado de 28/11 (proteção clássica ativa sem CI obrigatória; ruleset sem alvo) e responde se `configure-github.ps1` é idempotente e se mexe em proteção (#27).
- `scripts/configure-github.ps1` fixa UTF-8 na leitura da saída do `gh`, para reconhecer títulos com acento no Windows, e deixa de sugerir `-ProtectBranches` (#27).
- `.github/repository-setup.json`: #4 e #18 em M2; #30 em M4; #31 em M1 (#31).
- README (rotas) e `docs/contributions.md` apontam para o contrato das 14 rotas e para as páginas individuais (#21, #23).
- Plano, README e matriz de rastreabilidade com o re-escopo de M1 e #30 em M4 (#31, #30).
- README: seções Executar localmente (Linux/macOS e PowerShell), Testes e Análise estática com os comandos da CI; estrutura de pastas e status de 27/11 (#2, #3).
- `.github/branch-protection-main.json` passa a exigir o check `testes-e-analise` do app GitHub Actions (alternativa ao ruleset) (#27).
- A API não inicia sem as três variáveis do operador; `.env.example`, README (Executar localmente, com comandos Linux/macOS e PowerShell) e o teste de fumaça (`scripts/ci/smoke.py`) passam a defini-las (#12).
- README (rotas com coluna "Situação", estrutura, 401 com `WWW-Authenticate`), `docs/api/openapi.yaml` (`POST /operador/login` com `x-status: implemented`) e `docs/arquitetura.md` com a autenticação (#12).
- `docs/configuracao-github.md` registra o ruleset criado pelo responsável e como completá-lo (#27).
- `.gitignore` inclui os relatórios gerados pela CI (#3).
- Mensagens de commit passam a ser em inglês a partir de 27/11/2026 (steering, plano, README) (#2).
- Cobertura medida por pasta (`--cov=src/maquina_cafe`) na CI, no README, no relatório de qualidade e no `pyproject.toml`, para incluir `env.py` e as revisões do Alembic; limite de 75% inalterado. Spec da #4: implementação em três partes, nota do SQLAlchemy 2.1.9 e teste de bloqueio corrigido (#4).
- README: seção "Banco de dados e migrações" (onde o arquivo é criado, `alembic upgrade head`, como criar migração) (#4).
- README (banco criado na subida, estrutura) e `docs/arquitetura.md` (unidade de trabalho e `lifespan`) com a #4 concluída (#4).
- Specs de #2 e #3 aprovadas; exceção de configuração renomeada de `ConfiguracaoInvalida` para `InvalidSettingsError` na spec da #2, pela convenção de nomes e pela regra N818 do Ruff (#2).
- `docs/CONTEXT.md` reorganizado nas seções Estado atual, Próximos passos, Decisões e Bloqueios (#1).
- `docs/rastreabilidade.md` passa a ter as colunas Implementação e Documentação (#1).
- `docs/requisitos.md` recebe opções e propostas para as questões em aberto, incluindo a nova questão 5 sobre códigos HTTP de operações do operador no estado errado (#1).
- Definition of Done de `docs/plano-de-projeto.md` inclui spec, camadas, CHANGELOG, CONTEXT, relatório de qualidade e contribuições (#1).
- Template de PR inclui spec, OpenAPI/Postman, CHANGELOG, CONTEXT, relatório de qualidade e contribuições (#1).
- README atualizado com estrutura, documentação obrigatória, hooks e status de 25/11/2026 (#1).
- Fluxo de branches: trabalho em `feature/`, `fix/`, `docs/` e `test/` a partir de `main`, com PR revisado para `main`; regra de re-escopo de milestone por issue nova (plano, steering, README) (#1).
- `.github/repository-setup.json` e `scripts/configure-github.ps1` passam a usar M1–M5 e a proteger só `main` (#1).
- `docs/configuracao-github.md` reescrito com o estado aplicado em 25/11 e o comando de proteção (#27).
- Matriz de rastreabilidade liga requisitos às decisões e ADRs e inclui os testes de rollback de #9 e #11 (#1).
- ADR 0002 aceito com a opção A (SQLAlchemy 2.x + Alembic); opção B (`sqlite3`) registrada como rejeitada (#4).
- ADR 0003 totalmente aceito: `LIMITE_CREDITO_EXCEDIDO` (400) e `PEDIDO_NAO_CANCELAVEL` (409) confirmados; códigos de crédito por estado (D-4a) confirmados (#7, #11, #18).
- Questões de requisitos Q1–Q8 todas resolvidas (#1).
- Contas GitHub dos integrantes confirmadas no README e em `docs/contributions.md` (#23).
- README, steering e CONTEXT informam que a ativação dos hooks do Kiro não foi verificada e que testes e análise estática devem ser executados à mão até a verificação (#1).
- Critérios de aceite de #4, #5, #7, #11, #17, #21 e #22 atualizados no plano (#1).

### Fixed
- CI de `main` vermelha desde 04/12: o `opentelemetry-api` 1.46.0, dependência indireta do FastAPI, quebra o FastAPI 0.165.0 em toda requisição. `pyproject.toml` limita a `opentelemetry-api<1.46`; adendo de 04/12 no ADR 0006.

### Removed
- Arquivos `.gitkeep` de `src/maquina_cafe/*` e `tests/*`, substituídos por código (#2).
- Branch `develop`, abandonada; preservada como a tag `archive/develop` (ce5eca4, já contida em `main`) (#1).

## [0.0.0] - 2026-10-14
Base de planejamento (commit d1d8c44, sem tag Git). Nenhuma funcionalidade implementada.

### Added
- Especificação em PDF, README, contexto, requisitos, plano de projeto, matriz de rastreabilidade, arquitetura planejada e ADR 0001 da stack (PR #25, #1).
- Templates de issue e PR, `repository-setup.json`, script `scripts/configure-github.ps1` e estrutura de pastas `src/` e `tests/` (PR #25, #1).

[Unreleased]: https://github.com/romulorjr/Engenharia-de-Sistemas/compare/d1d8c44...HEAD
[0.0.0]: https://github.com/romulorjr/Engenharia-de-Sistemas/commit/d1d8c44
