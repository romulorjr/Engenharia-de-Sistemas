# Contexto do projeto

Arquivo vivo. Atualizar "Estado atual", "Próximos passos", "Decisões" e "Bloqueios" ao fim de cada sessão de trabalho. Última atualização: 30/11/2026.

Fonte normativa: [ESI - projeto maquina-cafe.pdf](../ESI%20-%20projeto%20maquina-cafe.pdf). Este documento registra estado e decisões; não substitui a especificação. Regras de trabalho do agente e da equipe: [.kiro/steering/project.md](../.kiro/steering/project.md).

## Escopo confirmado
Back-end de uma máquina de café, preferencialmente API REST; sem interface gráfica ou hardware. Cinco bebidas, seis reservatórios, crédito, pedidos, quatro estados, operador e relatórios. RN01–RN12, banco persistente, testes unitários e de integração, cobertura mínima de 75%, análise estática, documentação e sete artefatos finais. O PDF permite selecionar as regras viáveis no prazo e, se HTTP não for viável, uma classe de entrada local.

## Equipe (ordem alfabética)
Bruno de Andrade Gama Kraker, Pedro Henryk Bezerra Souza, Rodrigo Franco de Moraes, Rômulo Maurício Fonseca Júnior, Thales Iamamura. Contas GitHub confirmadas em 25/11/2026 em [contribuições](contributions.md); papéis a definir.

## Nomenclatura (Naming)
Decidida pelo responsável em 27/11/2026; regra completa no [steering](../.kiro/steering/project.md#nomenclatura-naming).
- Português para nomes do domínio do PDF (bebida, pedido, credito, estoque, estado, receita, reservatorio).
- Inglês para termos técnicos (Repository, Service, Controller, Settings, app factory), nomes de arquivos e módulos de código, nomes de testes e mensagens de commit.
- Documentação, docstrings, comentários e mensagens ao usuário continuam em português.
- **Exceções** (decidido em 28/11/2026). Exceções de domínio representam conceitos do domínio: português com sufixo `Error`. Decididas em 28/11: `SaldoInsuficienteError`, `EstoqueInsuficienteError`, `MaquinaOcupadaError`, `PedidoNaoCancelavelError`, `CapacidadeExcedidaError`, `LimiteCreditoExcedidoError`, `EstadoInvalidoError`; em 29/11: `ProdutoNaoEncontradoError`, `PedidoNaoEncontradoError`, `DadosInvalidosError`, `MaquinaEmManutencaoError`, `LimpezaPendenteError`. Exceções técnicas ficam em inglês: `InvalidSettingsError` (configuração), as de autenticação (#12) e as de persistência e infraestrutura que surgirem. A regra N818 do Ruff (nome de exceção termina em `Error`) continua ativa. Tabela completa (classe, código, HTTP, mensagem) na [spec da #18](../.kiro/specs/18-contrato-erros/design.md#exceções-de-domínio).

## Estado atual
Relatório de estado produzido em 25/11/2026 e atualizado em 30/11/2026, 11:00: #2, #3 e #18 em `main` (PRs #29 e #32, ambos aprovados por pedro-henryk); #18 fechada; início da execução paralela da onda 2.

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

**Não existe ainda**
- Regras RN01–RN12, endpoints do PDF, banco e migrações (#4), coleção Postman.
- Commits de um único autor humano (romulorjr). Revisões: uma (pedro-henryk, PR #29); #26 e #28 ainda sem revisão retroativa.

**Situação frente à especificação**
| Item do PDF | Situação |
|---|---|
| RN01–RN12 | Nenhuma implementada; interpretações decididas |
| 14 endpoints mínimos | 0 implementados; 2 descritos no contrato parcial |
| Estados PRONTA / PREPARANDO / AGUARDANDO_LIMPEZA / MANUTENCAO | Não implementados |
| Persistência | Não implementada; SQLAlchemy + Alembic decididos (ADR 0002); spec da #4 aprovada |
| Validação e erros padronizados | Implementados na #18 (PR #32, em revisão), com rotas de teste; cada rota do PDF usará o contrato |
| Swagger/OpenAPI ou Postman | Swagger da aplicação base em `/docs`; contrato parcial planejado em `docs/api/openapi.yaml` |
| Testes e cobertura ≥ 75% | 219 testes na CI do PR #32, cobertura 100% do código atual (aplicação base, erros e dinheiro) |
| Análise estática com métricas | Ruff e Radon na CI com limites; relatório em [quality-report.md](quality-report.md) |
| Padrões de projeto e diagrama | Repository e unidade de trabalho decididos (ADR 0002); diagrama do implementado em [arquitetura](arquitetura.md); State a decidir em #10 |
| E01 README | Instruções de execução, testes e análise estática; comandos de Windows não executados por um integrante |
| E02 API + documentação | Aplicação base com Swagger; sem endpoints do PDF |
| E03 relatório de qualidade | Duas medições reais em [quality-report.md](quality-report.md) |
| E04 documento de projeto | Ausente |
| E05 histórico de contribuições | Um autor humano; uma revisão (PR #29) |
| E06 declarações | Esqueleto em [contributions.md](contributions.md) |
| E07 vídeo | Ausente |

**Prazos:** em 29/11 faltam 10 dias para 09/12. M1 venceu em 27/11; restam abertas #1 (aguarda revisão retroativa do PR #26) e #31 (fecha com o PR #32). M2 vence em 01/12 com 8 issues, das quais só #18 está implementada; as outras seis do fluxo do cliente ainda não têm responsável. Caminho mais longo até a entrega: 10 issues em sequência (ver plano, quadro por título).

## Próximos passos
1. Responsável: revisar a #18 no [PR #32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) e decidir se a #4 entra no mesmo PR (combinado) ou se o PR #32 é mesclado só com a #18. Responder sobre `ERRO_HTTP` e as duas rotas sem dona (`GET /status`, `GET /pedidos/{id}`).
2. Responsável: marcar o PR #32 como "Ready for review" se ainda estiver como rascunho (em 29/11, 16:05, o GitHub ainda o mostrava como rascunho).
3. Agente, depois do item 1: implementar a #4, verificar na CI e atualizar a documentação.
4. Grupo: preencher a coluna "Responsável" do [quadro por título](plano-de-projeto.md#divisão-de-trabalho--quadro-por-título-atualizado-em-29112026), começando pelas issues de M2; decidir as divisões sugeridas para issues L.
5. Outros integrantes: revisão retroativa nos PRs #26 e #28; revisão do PR #32 (o ruleset exige 1 aprovação; um push novo descarta aprovações anteriores).
6. Integrante com Windows: executar os comandos de PowerShell do README.
7. Grupo: preencher [checkpoint-18-11.md](checkpoint-18-11.md).
8. PR de acompanhamento da #27: remover `.github/branch-protection-main.json` e a opção `-ProtectBranches` do script.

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
| 29/11/2026 | Implementação da #18: dois tipos de dinheiro (`ReaisEntrada`, `ReaisSaida`) em vez de um, para não confundir centavos com reais nos modelos de resposta; decisão do ADR 0007 inalterada | [design da #18](../.kiro/specs/18-contrato-erros/design.md#desvios-da-implementação-29112026) |

**Decisões pendentes (aguardando o responsável)**
1. `ERRO_HTTP` como código para status HTTP de erro do framework que não sejam 404 nem 405 (proposto na implementação da #18).
2. Donas das rotas `GET /status` ([P07]) e `GET /pedidos/{id}` ([P10]), propostas pelo agente.
3. #4 no PR #32 (combinado) ou PR #32 mesclado só com a #18.
4. Divisões sugeridas no quadro por título ([P21], [P23], [P09], [P10]); cada uma exige issue nova pela regra de re-escopo.
5. Distribuição das issues entre os cinco integrantes.
6. Conteúdo do registro do checkpoint.

## Bloqueios
| Bloqueio | Efeito | Mitigação |
|---|---|---|
| **Hooks do Kiro não estão ativos (não verificados)**. Conferido em 25/11, 26/11, 27/11, 28/11 e **29/11/2026, 16:40**: continua sem efeito (nenhuma saída de hook depois dos commits de código da #18) | Nenhuma evidência de carregamento até 29/11: nenhuma saída de hook apareceu nesta sessão. O Kiro lê os hooks ao iniciar a sessão, e os de `.kiro/hooks/` foram criados durante uma sessão aberta. No Kiro Web o workspace é `/projects/sandbox` e o repositório fica na subpasta `Engenharia-de-Sistemas/`: executados a partir da raiz do workspace, `python scripts/kiro/docs_guard.py` e `python scripts/kiro/quality_check.py` não encontram os arquivos e terminam com código 2, sem efeito em gatilhos Stop (testado em 26/11). | **Até corrigir, testes e análise estática devem ser executados à mão** na raiz do repositório (comandos do README) e a CI (`testes-e-analise`) é a verificação obrigatória. Verificar em sessão nova: no Kiro IDE, abrir a pasta do repositório como raiz e conferir os hooks no painel do Kiro; no Kiro Web, conferir se uma alteração em `src/` sem CHANGELOG faz o `docs-guard` manter o agente trabalhando. Se não carregarem, ajustar o diretório dos comandos e registrar aqui |
| Ambiente do agente (Kiro Web) sem acesso ao PyPI | O agente não instala FastAPI, Radon nem pytest-cov; roda localmente só Ruff e os testes unitários que não dependem de FastAPI | CI do GitHub Actions, cujos logs e artefatos o agente lê pela API. A stack não muda por causa disso (ADR 0002) |
| API GraphQL indisponível para o agente | O agente não marca PRs como prontos para revisão (`gh pr ready` e `markPullRequestReadyForReview` retornam HTTP 400) | Responsável marca pela interface (PR #32 ainda rascunho em 29/11, 16:05) |
| PowerShell indisponível no ambiente do agente | O agente não executa `scripts/configure-github.ps1` | Responsável executa localmente; executado com `-Apply` em 29/11 ([script](configuracao-github.md#script-configure-githubps1)) |
| Prazo de 10 dias, sem regra de negócio implementada; M2 com 8 issues até 01/12 | Risco de não cobrir RN01–RN12 com testes | Fluxo vertical primeiro; linha de corte no plano |
| Participação concentrada em uma conta e sem revisões | Risco para E05/E06 | Revisões dos PRs #26, #28 e #29 por outros integrantes; distribuir as issues de M2 |

## Trabalho contínuo
Ler este arquivo, o [plano](plano-de-projeto.md) e o [steering](../.kiro/steering/project.md) antes de mudanças. Conventional Commits e rastreabilidade requisito → issue → implementação → teste → documentação. Alterações funcionais atualizam testes e documentação no mesmo PR. Não modificar referências sincronizadas sob `sources/` no ambiente do projeto (instrução registrada em 14/10).
