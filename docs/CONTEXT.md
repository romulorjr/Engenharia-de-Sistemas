# Contexto do projeto

Arquivo vivo. Atualizar "Estado atual", "Próximos passos", "Decisões" e "Bloqueios" ao fim de cada sessão de trabalho. Última atualização: 14/12/2026.

Fonte normativa: [ESI - projeto maquina-cafe.pdf](../ESI%20-%20projeto%20maquina-cafe.pdf). Este documento registra estado e decisões; não substitui a especificação. Regras de trabalho do agente e da equipe: [.kiro/steering/project.md](../.kiro/steering/project.md).

## Escopo confirmado
Back-end de uma máquina de café, preferencialmente API REST; sem interface gráfica ou hardware. Cinco bebidas, seis reservatórios, crédito, pedidos, quatro estados, operador e relatórios. RN01–RN12, banco persistente, testes unitários e de integração, cobertura mínima de 75%, análise estática, documentação e sete artefatos finais. O PDF permite selecionar as regras viáveis no prazo e, se HTTP não for viável, uma classe de entrada local.

## Equipe (ordem alfabética)
Bruno de Andrade Gama Kraker, Pedro Henryk Bezerra Souza, Rodrigo Franco de Moraes, Rômulo Maurício Fonseca Júnior, Thales Iamamura. Contas GitHub confirmadas em 25/11/2026 em [contribuições](contributions.md); papéis, com a evidência de cada um, no [README](../README.md#equipe).

## Nomenclatura (Naming)
Decidida pelo responsável em 27/11/2026; regra completa no [steering](../.kiro/steering/project.md#nomenclatura-naming).
- Português para nomes do domínio do PDF (bebida, pedido, credito, estoque, estado, receita, reservatorio).
- Inglês para termos técnicos (Repository, Service, Controller, Settings, app factory), nomes de arquivos e módulos de código, nomes de testes e mensagens de commit.
- Documentação, docstrings, comentários e mensagens ao usuário continuam em português.
- **Exceções** (decidido em 28/11/2026). Exceções de domínio representam conceitos do domínio: português com sufixo `Error`. Decididas em 28/11: `SaldoInsuficienteError`, `EstoqueInsuficienteError`, `MaquinaOcupadaError`, `PedidoNaoCancelavelError`, `CapacidadeExcedidaError`, `LimiteCreditoExcedidoError`, `EstadoInvalidoError`; em 29/11: `ProdutoNaoEncontradoError`, `PedidoNaoEncontradoError`, `DadosInvalidosError`, `MaquinaEmManutencaoError`, `LimpezaPendenteError`. Exceções técnicas ficam em inglês: `InvalidSettingsError` (configuração), as de autenticação (#12: `AuthenticationError`, base de `InvalidCredentialsError` e `InvalidTokenError`, em `api/auth.py`) e as de persistência e infraestrutura que surgirem. A regra N818 do Ruff (nome de exceção termina em `Error`) continua ativa. Tabela completa (classe, código, HTTP, mensagem) na [spec da #18](../.kiro/specs/18-contrato-erros/design.md#exceções-de-domínio).

## Estado atual
**Situação em 14/12/2026: software completo em `main`.** Último PR que mudou o código da aplicação (`src/`): [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) (`cdb37c2`, 12/12/2026), a página `/demo/` com visual de máquina de café. Todas as regras RN01 a RN12, as 14 rotas do PDF e a interface web estão em `main`. Última CI verde de `main`: commit `3d0c2a1` ([run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676)), com **674 testes (397 unitários, 277 de integração), 100% de cobertura de linhas (1437/1437) e de ramos (168/168)**, Ruff (lint e formatação) sem erros, Radon com complexidade média A (1,79), nenhum aviso de classe C e MI A em todos os 56 módulos, pacote com migrações e `/demo/`, e fumaça com `uvicorn` OK. A mesma suíte, rodada localmente com os pacotes da CI, dá os mesmos números. Documentação final (README, relatório de qualidade, arquitetura, documento de projeto, OpenAPI, matriz, checklist, checkpoint e plano) revisada em 14/12/2026.

**Situação frente à especificação (14/12/2026)**
| Item do PDF | Situação |
|---|---|
| RN01–RN12 | Implementadas e testadas; o PR de cada regra está na [matriz de rastreabilidade](rastreabilidade.md) |
| 14 endpoints mínimos | Os 14 em `main`, documentados no Swagger (`/docs`), em `docs/api/openapi.yaml` e na coleção Postman (23 requisições). `test_openapi_contract.py` e `test_postman_collection.py` conferem que batem com a API |
| Estados PRONTA / PREPARANDO / AGUARDANDO_LIMPEZA / MANUTENCAO | Tabela de transições do ADR 0008 (`domain/state.py`); os 24 pares de estado e evento testados |
| Persistência | SQLite com migrações Alembic, repositories e unidade de trabalho (ADR 0002); testes de reinício e de pedidos concorrentes ([#79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79), [#78](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/78)) |
| Validação e erros padronizados | Contrato de erros do ADR 0003 em todas as rotas, com `ERRO_HTTP` aprovado em 01/12 |
| Swagger/OpenAPI ou Postman | Os três, mais a página `/demo/` ([#83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83), [#84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84), [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88)) |
| Testes e cobertura ≥ 75% | 674 testes, 100% de linhas e de ramos; critérios de caixa-preta em [docs/testes/caixa-preta.md](testes/caixa-preta.md) |
| Análise estática com métricas | Ruff e Radon na CI, com limites que quebram o build; artefato `relatorios-qualidade` em cada execução |
| Padrões de projeto e diagrama | [Documento de projeto](documento-de-projeto.md) (E04, [#82](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/82)): Repository e Unidade de Trabalho aplicados; tabela de transições no lugar do padrão State |
| E01 README | Instalação, execução, testes e análise para Linux e Windows (comandos de Windows verificados por Bruno em 08/12, [#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72)) |
| E02 API + documentação | Completo (ver as linhas acima) |
| E03 relatório de qualidade | [quality-report.md](quality-report.md) final, com conclusão e os números da última CI de `main` |
| E04 documento de projeto | Completo ([#82](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/82)); seção 4 conferida com o código final em 14/12/2026. Falta conferir no PDF da entrega que o diagrama cabe em uma página |
| E05 histórico de contribuições | Commits, PRs e revisões no GitHub; o [registro de contribuições](contributions.md#registro-de-mudanças) é completado pela equipe |
| E06 declarações | Responsabilidade de cada integrante, em [docs/contribuicoes/](contribuicoes/README.md). Este arquivo não registra a situação individual |
| E07 vídeo | Roteiro de teleprompter em [docs/video/roteiro.md](video/roteiro.md). O repositório não tem link de vídeo; falta gravar e publicar |

**Falta para a entrega (trabalho do grupo, sem código)**
- Gravar e publicar o vídeo (E07, #35) e pôr o link no README e no [checklist](entrega/checklist.md).
- Declarações (E06, #23): cada integrante escreve e confirma a própria página em [docs/contribuicoes/](contribuicoes/README.md).
- Registro de contribuições (E05): a equipe completa [docs/contributions.md](contributions.md).
- Auditoria final e entrega (#24): ensaio em pasta limpa e revisão dos sete artefatos pelo [checklist](entrega/checklist.md). Versão no CHANGELOG e release dependem de decisão do responsável.
- Opcional: quem participou do checkpoint registra o retorno do docente em [checkpoint-18-11.md](checkpoint-18-11.md), que hoje diz que não há registro.

**Registro de 30/11/2026** (histórico; o estado de cada item acima substitui o que segue):

**Execução paralela (30/11/2026).** Diretriz do responsável: máximo de vazão sem cortar escopo, em paralelo pelo grafo real de dependências, sem afrouxar nenhuma verificação (testes, cobertura ≥ 75%, Radon, Ruff, CI verde, 1 aprovação por PR). Folha de início: [kickoff](kickoff.md). Sete PRs abertos no mesmo dia, mesclados nesta ordem: kickoff; issues divididas; specs da onda 2; contratos da onda 2; rascunhos de E02, E04 e E06; código da [P12]; código da [P04] (parte 1). Números dos PRs e situação de cada um no fim de "Feito".

**Feito**
- Planejamento de 14/10 (PR #25).
- [PR #26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26), mesclado em `main` em 26/11 às 16:47 (Brasília) pelo responsável, **sem revisão de outro integrante**: governança, steering e hooks do Kiro, CHANGELOG, ADRs 0001–0005, decisões D-4a a D-4f e D-Q3/Q6/Q7/Q8, contrato OpenAPI parcial, registro do checkpoint, licença MIT.
- [PR #28](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/28) (specs de #2 e #3, ADR 0006), mesclado em 26/11 às 16:49, também sem revisão, na branch `docs/governanca-documentacao-kiro`, que já tinha sido mesclada em `main`. Por isso as specs **não chegaram a `main`**; elas entram pelo PR #29.
- [PR #29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29) **mesclado em `main` em 29/11 às 16:03**, com aprovação de pedro-henryk: primeiro merge com revisão de outro integrante e sob o ruleset. Fechou #2 e #3. Conteúdo, da branch `feature/2-3-app-base-ci`:
  - #2: `pyproject.toml` com dependências diretas fixadas, pacote `maquina_cafe` em camadas, `Settings`/`InvalidSettingsError`, `create_app`, `.env.example`;
  - #3: workflow `.github/workflows/ci.yml` (job `testes-e-analise`), configuração de pytest, coverage e Ruff, `scripts/ci/` (Radon com aviso em C e falha em D+/MI < A, fumaça com uvicorn, resumo), teste de camadas;
  - specs de #2 e #3 aprovadas e ADR 0006 aceito;
- CI do PR #29: run verde [46014939322](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46014939322) com 46 testes, cobertura 100% (linhas 33/33, ramos 4/4), Ruff sem erros, Radon CC média A (2,2) sem avisos e MI A em todos os módulos, fumaça OK. Run vermelho provocado [46015179174](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46015179174) prova que um teste quebrado falha o job.
- No GitHub: milestones M1–M5 e vínculos; `develop` arquivada; #22 fechada; [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) (aviso de depreciação do Starlette) em M4; [#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31) registra o re-escopo de M1 (#4 e #18 movidas para M2 em 28/11).
- **Proteção de `main` completa em 29/11:** o responsável atualizou o ruleset 28239929 com `.github/ruleset-main.json` (13:20) e removeu a proteção clássica. Verificação do agente às 13:31, publicada na [#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27): alvo `main`, sem bypass, administradores incluídos, 1 aprovação, conversas resolvidas, force push e exclusão bloqueados, check `testes-e-analise` obrigatório; proteção clássica ausente (404). O responsável confirmou e fechou a #27 às 15:37.
- Labels do plano aplicadas em 29/11 pelo `configure-github.ps1 -Apply` do responsável; #30 e #31, ausentes do JSON de `main`, receberam as labels pelo agente.
- Specs de #4 (`.kiro/specs/4-banco-inicializacao/`) e #18 (`.kiro/specs/18-contrato-erros/`) **aprovadas em 29/11** no [PR #32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) (rascunho; branch `feature/4-18-persistence-errors`, empilhada sobre o PR #29; mesclar depois do #29). Decisões registradas antes do código: ADR 0007 (saída monetária), adendo ao ADR 0003 (405, 500, `detalhes`), adendo ao ADR 0001 (um único processo), `motivo` em `docs/api/openapi.yaml`. Implementação depois da confirmação do responsável.
- **#18 implementada em 29/11** no [PR #32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32): exceções de domínio (`domain/errors.py`), `format_brl`, contrato de erros (`api/errors.py`), dinheiro (`api/money.py`, `api/responses.py`), OpenAPI ajustado (`api/openapi.py`), registro em `create_app`. CI verde no run [46300398169](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46300398169): 219 testes (152 unitários, 67 de integração), cobertura 100% (linhas 285/285, ramos 66/66), Ruff sem erros, Radon CC média A (2,24), maior B (8), sem avisos C, MI A em todos os módulos.
- Issue [#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33) "Interface web de demonstração" criada em M5 (extra, bloqueada) e quadro de divisão de trabalho por título no [plano](plano-de-projeto.md#divisão-de-trabalho--quadro-por-título-atualizado-em-29112026).
- **Rodada paralela de 30/11/2026** (todos os PRs abaixo aguardam 1 aprovação de outro integrante; ordem de merge na seção "Estado atual"):
  - [#38](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/38) kickoff da onda 2 (`docs/kickoff`); [#39](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/39) quatro divisões de issue (`docs/issues-divididas`; issues #34, #35, #36 e #37);
  - [#42](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/42) specs de [P05], [P07], [P09], [P10], [P11], [P13] e ADR 0008 proposto; [#43](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/43) contratos C-01 a C-15; [#44](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/44) rascunhos de E02 (OpenAPI das 14 rotas), E04 (documento de projeto) e E06 (modelos de declaração);
  - [#40](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/40) [P12] parte 1 (configuração, relógio, `TokenService`), rascunho, CI verde: 254 testes, 100%; [#41](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/41) [P04] parte 1 (conexão, migração `0001`, inicialização), CI verde: 243 testes, 100%.
  - Verificação do SQLAlchemy 2.1.9: a receita `BEGIN IMMEDIATE` da spec da #4 continua válida; o teste de bloqueio foi corrigido (desvios na spec da #4).

## Andamento por issue
Uma linha por issue, com o PR que levou cada parte a `main`. Situação em 14/12/2026.

**[P04] Criar banco, migrações e inicialização idempotente (#4):** em `main` em quatro partes ([#41](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/41), [#45](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/45), [#54](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/54), [#55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55)); issue fechada.

**[P05] Implementar cardápio e disponibilidade (#5):** em `main` ([#48](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/48), [#58](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/58)); issue fechada.

**[P06] Consultar estoque e alertas (#6):** revisada no [#67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67) e em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73); issue fechada.

**[P07] Inserir crédito e validar limites (#7):** em `main` ([#49](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/49), [#59](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/59)); issue fechada.

**[P08] Devolver troco (#8):** em `main` ([#60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60)); issue fechada.

**[P09] Aceitar pedido e debitar atomicamente (#9):** partes 1 a 3 em `main` ([#50](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/50), [#61](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/61), [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68)); parte 4 revisada no [#63](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/63) e em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73); issue fechada.

**[P10] Concluir preparo e controlar estados (#10):** revisada no [#64](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/64) e em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73); issue fechada. A RN07 (30ª conclusão) ficou na [P15].

**[P11] Cancelar pedido sem repor ingredientes (#11):** revisada no [#65](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/65) e em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73); issue fechada.

**[P12] Autenticar e autorizar operador (#12):** em `main` ([#40](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/40), [#46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46)); issue fechada.

**[P13] Entrar e sair da manutenção (#13):** revisada no [#66](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/66) e em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73); issue fechada.

**[P14] Reabastecer reservatórios (#14):** em `main` ([#51](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/51), [#74](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/74)); issue fechada.

**[P15] Registrar limpeza obrigatória (#15):** em `main` ([#75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75)), com a RN07; issue fechada.

**[P16] Alterar preço de bebida (#16):** em `main` ([#76](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/76)); issue fechada.

**[P17] Consultar relatório por período (#17):** em `main` ([#77](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/77)); issue fechada.

**[P19] Validar persistência e recuperação (#19):** testes de reinício em `main` ([#79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79)); issue fechada.

**Testar pedidos concorrentes com conexões independentes (#36):** em `main` ([#78](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/78)); issue fechada.

**[P20] Consolidar testes de caixa-preta e relatório de qualidade (#20):** documento de caixa-preta e teste de referências em `main` ([#81](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/81)); issue fechada. Relatório de qualidade final, com conclusão, em 14/12/2026.

**[P21] Documentar API, arquitetura e padrões (#21):** contrato das 14 rotas ([#44](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/44)), coleção Postman e testes de contrato ([#80](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/80)) em `main`; issue fechada.

**Documento de projeto e diagrama (E04) (#34):** versão final em `main` ([#82](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/82)); issue fechada. Seção 4 conferida com o código final em 14/12/2026.

**[P23] Reunir contribuições, declarações e vídeo (#23):** aberta. O registro de contribuições (E05) é completado pela equipe e cada integrante escreve e confirma a própria declaração (E06); este arquivo não registra a situação individual.

**Vídeo de demonstração (E07) (#35):** roteiro de teleprompter em `main` ([#56](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/56), [#69](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/69), [#71](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/71)); sem link de vídeo no repositório.

**Interface web de demonstração (#33):** completa em `main`: área do cliente ([#83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83)), área do operador ([#84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84)) e visual de máquina de café ([#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88)). Roteiro manual de 28 passos em Chrome headless sem erro de console; issue fechada.

**[P24] Auditar e entregar os sete artefatos (#24):** [checklist](entrega/checklist.md) em `main` desde o [#56](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/56), com a situação de cada artefato em 14/12/2026; o ensaio final não foi registrado, e não há release nem tag de versão.

## Próximos passos
Fila de PRs de código concluída em 12/12/2026 (issue [#53](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/53)). O que falta é do grupo:
1. Gravar o vídeo pelo [roteiro](video/roteiro.md) a partir do commit de `main` com a CI verde; publicar o link (#35).
2. Cada integrante: escrever e confirmar a própria declaração em `docs/contribuicoes/` (E06); a equipe completa o registro de contribuições (E05).
3. Auditoria final pelo [checklist de entrega](entrega/checklist.md) (#24): ensaio em pasta limpa e revisão dos sete artefatos; versão no CHANGELOG e release, se o responsável decidir.

## Roteiro do Vídeo
Roteiro completo, em formato de teleprompter: [docs/video/roteiro.md](video/roteiro.md) (#35). Começa por um tutorial para rodar a aplicação na gravação (instalação, variáveis, banco zerado, Swagger e `/demo/`); cada bloco tem quem fala e o tempo, o que mostrar na tela (arquivo, linhas, rota, botão) e o texto da fala. O PDF pede de 10 a 15 minutos "mostrando o código, a execução dos testes e as chamadas". Decisão de 04/12: os cinco integrantes apresentam, em 14 min 30 s. Gravar depois que a fila da issue #53 estiver em `main` com a CI verde (condição atendida em 12/12/2026), a partir de um clone limpo e de um banco novo; os blocos 5 a 7 numa só chamada, na mesma máquina.

| Tempo | Quem | Conteúdo |
|---|---|---|
| 0:00–1:30 | Rômulo | Abertura: problema, equipe, stack |
| 1:30–3:00 | Pedro | Arquitetura: camadas, Repository, Unidade de Trabalho, tabela de estados |
| 3:00–4:30 | Bruno | `aceitar_pedido` e o teste do exemplo do PDF; reversão da transação |
| 4:30–6:00 | Rodrigo | 674 testes (397 unitários, 277 de integração), 100% de linhas e ramos; Ruff, Radon, relatório de qualidade |
| 6:00–9:30 | Thales | Cliente no Swagger e em `/demo/`: 400, 409, conclusão, 402, troco, cancelamento |
| 9:30–11:30 | Pedro | Operador: 401, login, alerta, 409 fora da manutenção, manutenção, 422, limpeza, preço, relatório |
| 11:30–13:00 | Rodrigo | Reinício sem perda de dados, CI, E01 e E02 |
| 13:00–14:30 | Rômulo | Uso de agentes de IA, rastreabilidade, encerramento |

## Decisões
| Data | Decisão | Registro |
|---|---|---|
| 14/10/2026 | Stack Python 3.12, FastAPI, SQLAlchemy 2.x, Alembic, SQLite, pytest, Ruff, Radon | [ADR 0001](adr/0001-escolha-da-stack.md) |
| 14/10/2026 | Checkpoint 18/11/2026 e entrega 09/12/2026; fuso America/Sao_Paulo | Este arquivo |
| 25/11/2026 | Documentação obrigatória em todo PR: README, CONTEXT, plano, CHANGELOG, ADR, OpenAPI/Postman, testes, diagrama, relatório de qualidade e contribuições | [steering](../.kiro/steering/project.md) |
| 25/11/2026 | Hooks do Kiro versionados em `.kiro/hooks/`, com scripts Python multiplataforma em `scripts/kiro/` | [CHANGELOG](../CHANGELOG.md) |
| 25/11/2026 | Commits gerados pelo agente aparecem com autor `Kiro Agent` e são registrados com quem os solicitou | [contribuições](contributions.md) |
| 25/11/2026 | Replanejamento M1–M5 aprovado; re-escopo de milestone exige issue nova; #1, #18, #27 em M1, #23 em M5, #22 sem milestone | [plano](plano-de-projeto.md#replanejamento-aprovado-em-25112026) |
| 25/11/2026 | `develop` abandonada (tag `archive/develop`); branches `feature/`, `fix/`, `docs/`, `test/` a partir de `main`; PR revisado para `main`; `main` protegida com CI obrigatória | [plano](plano-de-projeto.md#branches-commits-e-prs), README "Branching", #27 |
| 26/11/2026 | Persistência: opção A, SQLAlchemy 2.x + Alembic; opção B (`sqlite3`) rejeitada; transações `BEGIN IMMEDIATE` na camada de serviços | [ADR 0002](adr/0002-persistencia-e-atomicidade.md) |
| 25/11/2026 | D-4a: crédito só em PRONTA (409 `MAQUINA_OCUPADA` em PREPARANDO, 503 em MANUTENCAO/AGUARDANDO_LIMPEZA); troco em qualquer estado. Códigos confirmados em 26/11 | [requisitos](requisitos.md#decisões-de-interpretação-25112026), [ADR 0003](adr/0003-modelo-de-erros.md) |
| 25/11/2026 | D-4b: saldo nunca passa de R$ 50; inserção excedente rejeitada inteira | requisitos, ADR 0003 |
| 25/11/2026 | D-4c: relatório com `from`/`to` ISO 8601, obrigatórios e inclusivos; 400 se ausente ou inválido | requisitos |
| 25/11/2026 | D-4d: JWT HS256 de 1 hora; credenciais e segredo por ambiente; 401 sem token válido | [ADR 0004](adr/0004-autenticacao-operador-jwt.md) |
| 25/11/2026 | D-4e: reais com duas casas no JSON; centavos internamente | [ADR 0005](adr/0005-representacao-monetaria.md) |
| 25/11/2026 | D-4f: 409 `ESTADO_INVALIDO` para operador no estado errado; 503 só para o cliente | ADR 0003 |
| 26/11/2026 | D-Q3: `disponivel` = estoque para uma unidade (receita, açúcar da receita = 0 g) e 1 copo; crédito e estado fora do cálculo | requisitos, [openapi.yaml](api/openapi.yaml) |
| 26/11/2026 | D-Q6: `from`/`to` com ou sem fuso; sem fuso = UTC−03:00; `Z` e deslocamentos aceitos; data sem hora e `from` > `to` → 400; só CONCLUIDO pelo instante de conclusão | requisitos, openapi.yaml |
| 26/11/2026 | D-Q7: 400 `LIMITE_CREDITO_EXCEDIDO`, inserção inteira rejeitada | requisitos, ADR 0003 |
| 26/11/2026 | D-Q8: 409 `PEDIDO_NAO_CANCELAVEL` para pedido CONCLUIDO ou CANCELADO | requisitos, ADR 0003 |
| 25/11/2026 | Licença MIT para os cinco integrantes; PDF da disciplina não coberto (confirmado em 26/11) | [LICENSE](../LICENSE) |
| 26/11/2026 | Contas GitHub confirmadas; arquivo mantém o nome `docs/contributions.md` | [contribuições](contributions.md) |
| 26/11/2026 | Checkpoint de 18/11 realizado; #22 fechada com registro | [checkpoint-18-11.md](checkpoint-18-11.md) |
| 26/11/2026 | Contrato OpenAPI parcial escrito à mão em `docs/api/openapi.yaml` até a #21, que o substitui pelo OpenAPI gerado | openapi.yaml |
| 27/11/2026 | Specs de #2 e #3 aprovadas; #2 e #3 implementadas juntas em um PR, por causa da limitação do ambiente do agente | [spec #2](../.kiro/specs/2-aplicacao-base/requirements.md), [spec #3](../.kiro/specs/3-ci-qualidade/requirements.md) |
| 27/11/2026 | Nomenclatura: domínio em português; termos técnicos, arquivos e módulos de código, testes e commits em inglês | [Nomenclatura](#nomenclatura-naming), steering |
| 27/11/2026 | Dependências diretas fixadas com `==`; indiretas pelo pip; Python 3.12 fixo na CI; lock com hashes fora do escopo | [ADR 0006](adr/0006-estrategia-de-testes.md) |
| 27/11/2026 | Teste de camadas mantido; falha é regressão real | ADR 0006 |
| 27/11/2026 | Radon: falha em CC classe D+ e MI abaixo de A; aviso em CC classe C; limites não são reduzidos para a CI passar | ADR 0006 |
| 27/11/2026 | ADR 0006 (estratégia de testes) aceito | ADR 0006 |
| 27/11/2026 | Implementação de #2 e #3 em branch nova (`feature/2-3-app-base-ci`, PR #29), porque o PR #28 já estava fechado; as specs entram em `main` por esse PR | PR #29 |
| 27/11/2026 | Proteção de `main` pelo ruleset existente, com PR obrigatório, check `testes-e-analise` fixado no app GitHub Actions e sem bypass (proposta do agente, a aplicar pelo responsável) | [configuração do GitHub](configuracao-github.md#proteção-de-main), `.github/ruleset-main.json` |
| 28/11/2026 | Fonte única da proteção de `main`: o ruleset de `.github/ruleset-main.json`, sem bypass; a proteção clássica é removida depois que o ruleset for confirmado. #27 só fecha com a verificação de todos os critérios | [configuração do GitHub](configuracao-github.md#proteção-de-main), #27 |
| 28/11/2026 | Nomes de exceções: domínio em português com `Error`; técnicas em inglês; N818 ativa | [Nomenclatura](#nomenclatura-naming) |
| 28/11/2026 | M1 re-escopo: #4 e #18 para M2 | [#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31), [plano](plano-de-projeto.md#replanejamento-aprovado-em-25112026) |
| 28/11/2026 | #30 (httpx2) em M4, prioridade baixa; revisitar só se o aviso virar erro ou bloquear atualização de dependência | [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) |
| 28/11/2026 | Lacuna de governança dos PRs #26 e #28 registrada; revisão retroativa pedida aos outros integrantes | [contribuições](contributions.md#lacuna-de-governança-prs-26-e-28-registrada-em-28112026) |
| 28/11/2026 | Desvios da implementação de #2/#3 aprovados (`InvalidSettingsError`, artefatos `pytest-junit.xml` e `radon-gate.json`, teste de camadas fora das camadas, ruleset como arquivo principal, commits em inglês) | PR #29 |
| 28/11/2026 | Specs de #4 e #18 podem ser escritas; implementação só depois de confirmada a proteção de `main` | este arquivo |
| 29/11/2026 | Saída monetária: opção B (tipo `Reais` vira `float` no JSON, `MoneyJSONResponse` escreve duas casas, `float` só para dinheiro, teste de corpo bruto por rota); substitui a parte de saída do ADR 0005 | [ADR 0007](adr/0007-saida-monetaria.md) |
| 29/11/2026 | Códigos `METODO_NAO_PERMITIDO` (405) e `ERRO_INTERNO` (500, sem detalhes internos no corpo, detalhes no log); `detalhes` como lista de `{campo, motivo}` sem texto livre | [ADR 0003, adendo](adr/0003-modelo-de-erros.md#adendo-de-29112026) |
| 29/11/2026 | Nomes `ProdutoNaoEncontradoError`, `PedidoNaoEncontradoError`, `DadosInvalidosError`, `MaquinaEmManutencaoError`, `LimpezaPendenteError`; exceções de autenticação na #12 | [Nomenclatura](#nomenclatura-naming), spec da #18 |
| 29/11/2026 | Esquema da #4: só máquina e seis reservatórios; preços na #5 e pedidos na #9; cardápio (nomes, receitas, tempos) como constantes no código | spec da #4 |
| 29/11/2026 | Migrações na inicialização com um único processo; aviso se `WEB_CONCURRENCY` > 1 | [ADR 0001, adendo](adr/0001-escolha-da-stack.md#adendo-de-29112026--um-único-processo) |
| 29/11/2026 | Limitação da entrada monetária (literais com mais de 15 algarismos arredondados pelo parser JSON) aceita como conhecida; sem parser próprio | ADR 0007 |
| 29/11/2026 | #4 e #18 implementadas juntas no PR #32; ordem de merge #29 e depois #32 | PR #32 |
| 29/11/2026 | Proteção de `main` aplicada como ruleset único, sem bypass; proteção clássica removida; verificada pelo agente | [configuração do GitHub](configuracao-github.md#proteção-de-main), #27 |
| 29/11/2026 | `configure-github.ps1 -Apply` executado pelo responsável sem `-ProtectBranches` | [configuração do GitHub](configuracao-github.md#script-configure-githubps1) |
| 29/11/2026 | #27 fechada pelo responsável depois da própria verificação; ruleset é a fonte única da proteção | #27 |
| 29/11/2026 | As quatro interpretações do design da #18 aprovadas (`motivo` em lista fechada; "Dados inválidos: {n} problemas encontrados."; teto de 10¹⁴ centavos; `FORMATO_INVALIDO`) | spec da #18 |
| 29/11/2026 | Issue [#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33) "Interface web de demonstração": extra, M5, `prioridade:baixa`, `status:bloqueado`; não substitui testes nem duplica regras | #33 |
| 29/11/2026 | Tabelas de divisão de trabalho usam o título da issue como chave e o número só como referência | [plano](plano-de-projeto.md#divisão-de-trabalho--quadro-por-título-atualizado-em-29112026), steering |
| 29/11/2026 | Proposta do agente, a confirmar: `GET /status` em [P07] e `GET /pedidos/{id}` em [P10]; o plano não atribuía essas rotas | plano, #33 |
| 30/11/2026 | `GET /status` é da #7; `GET /pedidos/{id}` é da #10 | decisão do responsável; specs da #7 e da #10 |
| 30/11/2026 | Instantes na API com deslocamento −03:00 e precisão de segundos | decisão do responsável; contrato C-12 |
| 30/11/2026 | Módulo do preparo: `services/preparation.py` | decisão do responsável; contrato C-07 |
| 30/11/2026 | Specs de [P05], [P07], [P09], [P10], [P11], [P13] aprovadas; ADR 0008 aceito (enum + tabela de transições) | PR #42, [ADR 0008](adr/0008-controle-de-estados.md) |
| 30/11/2026 | A interface web de demonstração (#33) faz parte do produto final pretendido; a API funcional, testada e documentada continua sendo a prioridade. A interface consome só a API, sem regra de negócio, e começa depois do fluxo do cliente estável (cardápio, crédito, pedido, preparo, cancelamento, troco) | decisão do responsável; #33 |
| 30/11/2026 | PRs #38 a #44 mesclados em `main` (#41 primeiro); atualizar a branch com `main` pela API não descartou as aprovações | este arquivo |
| 30/11/2026 | Seção "Andamento por issue" no CONTEXT: uma linha por issue, cada PR altera só a própria | este arquivo |
| 29/11/2026 | Implementação da #18: dois tipos de dinheiro (`ReaisEntrada`, `ReaisSaida`) em vez de um, para não confundir centavos com reais nos modelos de resposta; decisão do ADR 0007 inalterada | [design da #18](../.kiro/specs/18-contrato-erros/design.md#desvios-da-implementação-29112026) |
| 30/11/2026 | Rodada paralela: vazão máxima sem cortar escopo nem afrouxar verificações; sete PRs no mesmo dia, ordem de merge fixa | este arquivo, [kickoff](kickoff.md) |
| 30/11/2026 | Limite de 400 linhas por PR de código, contando src/, tests/, scripts/ e configuração (pyproject, alembic.ini, workflows), sem Markdown; acima disso, dividir antes de abrir. [P12] em 2 PRs (395 linhas na parte 1); [P04] em 3 PRs (396 na parte 1), em sequência, sem PRs empilhados | [kickoff](kickoff.md), spec da #4 (desvios) |
| 30/11/2026 | Specs da onda 2 em `.kiro/specs/` (regra do steering), com índice em `docs/specs/wave-2/README.md` | PR #42 |
| 30/11/2026 | Divisões: [P21] → E02 + #34 (E04); [P23] → E05/E06 + #35 (E07); teste de concorrência da [P09] → #36; RN07 de [P10] para [P15] (#37) | PR #39 |
| 30/11/2026 | Proposta: módulos `services/preparation.py`, `api/routes/products.py`, `credit.py`, `orders.py`, `maintenance.py`, `login.py` (nomes de módulo em inglês) | PR #42, contratos |
| 01/12/2026 | `ERRO_HTTP` aprovado: status HTTP de erro lançado pelo framework que não seja 404 nem 405 mantém o status e os cabeçalhos e responde `{"erro": "ERRO_HTTP", "mensagem": "Não foi possível atender à requisição."}`. Já estava implementado e testado desde a #18 (`test_other_http_errors_keep_status_and_headers`); só a documentação mudou | decisão do responsável; #18 |
| 01/12/2026 | Fase de revisão: o código de RN01–RN12 e das 14 rotas está pronto. Pedro, Bruno, Rodrigo e Thales revisam, testam localmente e aprovam; o agente Kiro abre a fila B em lotes de 5 a partir da base da pilha, atualiza cada PR com `main` e corrige a CI; o agente Claude, de um integrante, ajuda nas revisões e na documentação e mantém o E03 | decisão do responsável; [contribuições](contributions.md#fase-de-revisão-e-validação-desde-01122026), #53 |
| 03/12/2026 | Rodrigo entra no rodízio de revisão; integrantes aprovam mas não clicam em merge (quem mescla é o responsável ou o agente Kiro); PR empilhado leva o aviso "⚠️ DO NOT MERGE" no topo; a matriz de rastreabilidade cita o PR de cada parte mesclada; número de testes para documentos, vídeo e declarações: o do produto completo (674 em 03/12) | decisão do responsável; [contribuições](contributions.md) |
| 04/12/2026 | Número oficial de testes: 674 (397 unitários, 277 de integração), 100% de linhas e 100% de ramos. Vídeo dividido entre os cinco integrantes, em 14 min 30 s, nos blocos de [docs/video/roteiro.md](video/roteiro.md) | decisão do responsável; #35 |
| 09/12/2026 | Os PRs #63 a #67 foram mesclados em 08/12 nas bases empilhadas, não em `main`. O conteúdo, já revisado e aprovado, entra em `main` num PR só ([#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73)), acima do limite de 400 linhas por decisão do responsável. Os PRs restantes (lotes 3 a 5) passam a ter base `main`, com o aviso "DO NOT MERGE" e a ordem de merge na issue #53 | decisão do responsável; #53 |
| 12/12/2026 | Página `/demo/` com cara de máquina de café para o vídeo: botões de moedas e cédulas e contador de açúcar passam a ser permitidos no HTML como atalhos de valor (exceção ao Requisito 1.1 da #33); o servidor continua aceitando ou recusando. Botão único Troco/Cancelar | decisão do responsável; [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) |

**Decisões pendentes (aguardando o responsável)**
1. Número de versão e release da entrega: o CHANGELOG continua em `[Unreleased]` e não há release no GitHub (14/12/2026).

Resolvidas ou superadas em 14/12/2026: a distribuição das issues entre os integrantes foi superada pela decisão de 01/12/2026 (fase de revisão); o registro do checkpoint foi completado com o que o repositório comprova, e o retorno do docente não tem registro.

## Bloqueios
| Bloqueio | Efeito | Mitigação |
|---|---|---|
| **Hooks do Kiro não estão ativos (não verificados)**. Conferido em 25/11, 26/11, 27/11, 28/11, 29/11 e **30/11/2026**: continua sem efeito (nenhuma saída de hook depois dos commits de código dos PRs #40 e #41) | Nenhuma evidência de carregamento até 29/11: nenhuma saída de hook apareceu nesta sessão. O Kiro lê os hooks ao iniciar a sessão, e os de `.kiro/hooks/` foram criados durante uma sessão aberta. No Kiro Web o workspace é `/projects/sandbox` e o repositório fica na subpasta `Engenharia-de-Sistemas/`: executados a partir da raiz do workspace, `python scripts/kiro/docs_guard.py` e `python scripts/kiro/quality_check.py` não encontram os arquivos e terminam com código 2, sem efeito em gatilhos Stop (testado em 26/11). | **Até corrigir, testes e análise estática devem ser executados à mão** na raiz do repositório (comandos do README) e a CI (`testes-e-analise`) é a verificação obrigatória. Verificar em sessão nova: no Kiro IDE, abrir a pasta do repositório como raiz e conferir os hooks no painel do Kiro; no Kiro Web, conferir se uma alteração em `src/` sem CHANGELOG faz o `docs-guard` manter o agente trabalhando. Se não carregarem, ajustar o diretório dos comandos e registrar aqui |
| Ambiente do agente (Kiro Web) sem acesso ao PyPI | O agente não instala FastAPI, Radon nem pytest-cov; roda localmente só Ruff e os testes unitários que não dependem de FastAPI | CI do GitHub Actions, cujos logs e artefatos o agente lê pela API. A stack não muda por causa disso (ADR 0002) |
| API GraphQL indisponível para o agente | O agente não marca PRs como prontos para revisão (`gh pr ready` e `markPullRequestReadyForReview` retornam HTTP 400) | Responsável marca pela interface (PR #32 ainda rascunho em 29/11, 16:05) |
| PowerShell indisponível no ambiente do agente | O agente não executa `scripts/configure-github.ps1` | Responsável executa localmente; executado com `-Apply` em 29/11 ([script](configuracao-github.md#script-configure-githubps1)) |
| Prazo de 9 dias, sem regra de negócio em `main`; M2 (01/12) não será cumprida | Risco de não cobrir RN01–RN12 com testes até 09/12 | Fluxo vertical primeiro; linha de corte no plano; specs e contratos permitem trabalho em paralelo. **Encerrado:** RN01–RN12 em `main` com testes desde 09/12/2026, sem usar a linha de corte |
| Cada merge exige uma aprovação humana, e o ruleset "strict" + "dismiss stale" obriga a atualizar a branch e reaprovar depois de cada merge anterior | Sete PRs em fila custam pelo menos sete ciclos de revisão, e a [P04] sozinha precisa de três em sequência | Revisor do dia (rodízio do kickoff); aprovar logo depois da atualização da branch; mesclar no mesmo dia. **Encerrado:** a fila de PRs de código terminou em 12/12/2026 |
| [P04] está no caminho mais longo e é a última na ordem de merge combinada | A unidade de trabalho (parte 3) só abre depois de duas aprovações da [P04]; [P05], [P07], [P09] e [P13] não fecham sem ela | Considerar antecipar o #41 na ordem de merge; partes 2 e 3 já planejadas na spec. **Encerrado:** [P04] em `main` desde 01/12/2026 (#55) |
| Participação concentrada em uma conta e sem revisões | Risco para E05/E06 | Revisões dos PRs #26, #28 e #29 por outros integrantes; distribuir as issues de M2. Desde 29/11/2026 o ruleset exige a aprovação de outro integrante em todo merge em `main`; E05 e E06 ficam com a equipe e cada integrante |

## Trabalho contínuo
Ler este arquivo, o [plano](plano-de-projeto.md) e o [steering](../.kiro/steering/project.md) antes de mudanças. Conventional Commits e rastreabilidade requisito → issue → implementação → teste → documentação. Alterações funcionais atualizam testes e documentação no mesmo PR. Não modificar referências sincronizadas sob `sources/` no ambiente do projeto (instrução registrada em 14/10).
