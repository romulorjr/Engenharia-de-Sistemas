# Contribuições

Base para as entregas E05 (histórico no Git) e E06 (declaração individual). Issue [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23). Este registro precisa coincidir com commits, PRs e revisões. Cada integrante escreve e confirma a própria declaração; ninguém declara trabalho de outra pessoa.

## Integrantes e contas GitHub
As contas abaixo são colaboradoras do repositório. A correspondência com os nomes foi confirmada pelo responsável (romulorjr) em 26/11/2026.

| Integrante | Conta GitHub | Papel |
|---|---|---|
| Bruno de Andrade Gama Kraker | BrunoKraker | Revisão, teste local e aprovação dos PRs (desde 01/12/2026) |
| Pedro Henryk Bezerra Souza | pedro-henryk | Revisão, teste local e aprovação dos PRs (desde 01/12/2026) |
| Rodrigo Franco de Moraes | rodr1gofm | Revisão, teste local e aprovação dos PRs (desde 01/12/2026; aprovou #55 e #56) |
| Rômulo Maurício Fonseca Júnior | romulorjr | Responsável: decisões de produto; solicita e acompanha o trabalho do agente Kiro |
| Thales Iamamura | t-iamamura | Revisão, teste local e aprovação dos PRs (desde 01/12/2026) |

## Revisões

### Lacuna de governança: PRs #26 e #28 (registrada em 28/11/2026)
**O que aconteceu.** Em 26/11/2026 o PR #26 foi mesclado em `main` às 16:47 e o PR #28 às 16:49 (horário de Brasília), com dois minutos de diferença, ambos pela mesma conta (romulorjr), que também solicitou o trabalho do agente. Nenhum dos dois teve aprovação ou comentário de revisão de outro integrante (0 revisões no GitHub). Na época, `main` não tinha proteção ativa, então nada impediu o merge. O PR #28 ainda foi mesclado na branch do #26, que já estava em `main`, e as specs só chegam a `main` pelo PR #29.

**O que muda para não repetir.**
- Desde 29/11/2026 `main` é protegida só pelo ruleset de `.github/ruleset-main.json` ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27)): vale também para administradores (sem bypass), exige 1 aprovação, descarta aprovações após novo push, exige conversas resolvidas e o check `testes-e-analise`, bloqueia force push e exclusão. A proteção clássica, ativa entre 28 e 29/11, foi removida.
- Regra de trabalho mantida: nenhum PR é mesclado sem aprovação de outro integrante, inclusive os gerados pelo agente.

**Revisão retroativa.** Em 28/11/2026 foi pedido aos outros quatro integrantes, por comentário nos PRs #26 e #28, que deixem uma revisão (tipo "Comment") nesses PRs. Quando houver, anotar o revisor na coluna "Revisor" abaixo.

## Uso de agente de IA
Commits com autor `Kiro Agent` foram gerados pelo agente Kiro em sessões abertas pela conta indicada na coluna "Solicitado por". O integrante que solicitou revisa o PR e responde pelo conteúdo. Confirmar com o docente se o uso precisa constar também nas declarações individuais.

Desde 01/12/2026 há um segundo agente, Claude, usado por um integrante (conta: [A definir por Rômulo]). Ele comenta nas revisões, ajuda na documentação e mantém o relatório de qualidade (E03, `docs/quality-report.md`) e a própria nota de uso.

## Fase de revisão e validação (desde 01/12/2026)
O código das regras RN01–RN12 e das 14 rotas do PDF está pronto, dividido em PRs empilhados de até 400 linhas (fila na issue [#53](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/53)). A participação dos integrantes passa de escrever código para revisar, testar e entender o que foi entregue.

| Quem | Faz |
|---|---|
| Pedro, Bruno, Rodrigo e Thales | Revisam os PRs do lote atual na ordem da #53: leem a descrição e o diff, rodam os testes indicados, conferem a rota no Swagger (`/docs`) ou na página `/demo/` e dão a aprovação formal. Cada um registra na própria página de [docs/contribuicoes/](contribuicoes/README.md) o que revisou e testou. |
| Rômulo (responsável) | Decide questões de produto e acompanha a fila. Não aprova os PRs do agente Kiro, que saem pela conta dele. |
| Agente Kiro (sessões de romulorjr) | Abre a fila B em lotes de 5 a partir da base da pilha, atualiza cada PR com `main` depois de cada merge, corrige falhas de CI causadas pelas atualizações e mantém a #53. Mescla só PR com aprovação válida no head atual e CI verde. |
| Agente Claude (de um integrante) | Comenta nas revisões, ajuda na documentação e mantém o E03. |

Regras da fase:
- A aprovação que conta para o ruleset é de um integrante, no head atual do PR. Revisão de agente entra como comentário e não substitui a leitura de quem aprova: o vídeo (E07) e a declaração (E06) pedem que cada integrante explique o código que aprovou.
- Em PR empilhado (base diferente de `main`), revise e comente já. A aprovação formal vale quando a base for `main`: dada antes, o ruleset pode descartá-la quando a base mudar (aconteceu com os PRs #48 a #52 em 01/12), e o agente pede de novo na #53.
- Cada PR diz no topo qual é a base, o que revisar em 5 minutos e como testar localmente.
- **Integrantes aprovam, mas não clicam em merge** (decisão do responsável de 03/12/2026). Quem mescla é o responsável ou o agente Kiro, depois de atualizar a branch com `main` e esperar a CI. PR empilhado leva no topo da descrição: "⚠️ DO NOT MERGE. This PR is stacked. The owner (Rômulo/Kiro) will merge it after the base is updated."

## Registro de mudanças
Uma linha por PR ou mudança relevante. Manter em ordem cronológica.

| Data | PR / branch | Issue | Mudança | Autor dos commits | Solicitado por | Revisor |
|---|---|---|---|---|---|---|
| 14/10/2026 | #25 | #1 | Planejamento, requisitos, ADR 0001, templates e estrutura inicial | romulorjr | romulorjr | — |
| 25/11/2026 | [#26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26) | #1 | Relatório de estado, replanejamento proposto, steering/hooks do Kiro, CHANGELOG, índice de ADR, relatórios de qualidade e contribuições | Kiro Agent | romulorjr | Mesclado sem revisão |
| 25/11/2026 | [#26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26) | #1, #27 | Registro das decisões de 25/11 (requisitos D-4a a D-4f, ADRs 0002–0005, LICENSE MIT, branching); no GitHub: milestones M1–M5, vínculos, arquivamento de `develop`, issue #27 e comentários nas issues afetadas | Kiro Agent | romulorjr (decisões) | Mesclado sem revisão |
| 26/11/2026 | [#26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26) | #1, #4, #22, #27 | Segunda rodada de decisões: ADR 0002 aceito (opção A), D-Q3/D-Q6/D-Q7/D-Q8, contrato OpenAPI parcial, registro do checkpoint, contas confirmadas, instruções de execução da configuração do GitHub; no GitHub: #22 fechada, #27 e comentários atualizados | Kiro Agent | romulorjr (decisões) | Mesclado sem revisão |
| 26/11/2026 | [#28](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/28) | #2, #3 | Specs da aplicação base e da CI (requisitos, design, tarefas) e ADR 0006 proposto; sem código | Kiro Agent | romulorjr | Mesclado sem revisão |
| 27/11/2026 | [#29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29) | #2, #3, #27 | Aplicação base, CI `testes-e-analise`, scripts de Radon/fumaça/resumo, teste de camadas, specs aprovadas, ADR 0006 aceito, ruleset recomendado | Kiro Agent | romulorjr | pedro-henryk (aprovado em 29/11/2026) |
| 28/11/2026 | [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) | #4, #18, #27, #31 | Specs de #4 e #18; re-escopo de M1 (#31); nomes de exceção; registro da lacuna de governança; estado e plano da proteção de `main`; correção de UTF-8 no `configure-github.ps1` | Kiro Agent | romulorjr | pedro-henryk |
| 29/11/2026 | [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) | #4, #18, #27 | ADR 0007, adendos aos ADRs 0001 e 0003, specs de #4 e #18 aprovadas, `DetalheErro` no OpenAPI, verificação e documentação do estado final da proteção; labels em #30 e #31 | Kiro Agent | romulorjr (decisões) | pedro-henryk |
| 29/11/2026 | issue [#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33) | #33 | Issue "Interface web de demonstração" criada (M5, bloqueada); quadro de divisão de trabalho por título em `docs/plano-de-projeto.md` | Kiro Agent | romulorjr | — |
| 29/11/2026 | [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) | #18 | Implementação do contrato de erros e do dinheiro na API: exceções de domínio, handlers, `ReaisEntrada`/`ReaisSaida`, `MoneyJSONResponse`, OpenAPI ajustado, 173 testes | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#38](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/38) | #1 | Kickoff da onda 2 (`docs/kickoff.md`), regra de branch pelo título, seção "Onda 2" no steering, plano de execução paralela no CONTEXT | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#39](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/39) | #9, #10, #15, #21, #23, #37 | Quatro divisões de issue; issues #34, #35, #36 e #37 criadas com comentários nas issues de origem | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#40](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/40) | #12 | [P12] parte 1: `Settings` do operador, `Clock`/`SystemClock`, `TokenService`, PyJWT, spec da #12 | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#41](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/41) | #4 | [P04] parte 1: domínio da máquina e do estoque, conexão SQLite com `BEGIN IMMEDIATE`, migração `0001`, `initialize_database`, cobertura por pasta | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#42](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/42) | #5, #7, #9, #10, #11, #13 | Specs da onda 2 (86 testes planejados) e ADR 0008 proposto | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#43](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/43) | #4, #5, #7, #9–#13 | Contratos C-01 a C-15 em `docs/contratos/wave-2.md` | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#44](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/44) | #21, #23, #34 | Rascunhos de E02 (OpenAPI das 14 rotas), E04 (documento de projeto) e E06 (modelos por integrante) | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#45](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/45) | #4 | [P04] parte 2: CLI do Alembic, modelos ORM, migrações no wheel | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46) | #12 | [P12] parte 2: `POST /operador/login` e `require_operator` | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#47](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/47) | #1 | Decisões de 30/11 e seção "Andamento por issue" no CONTEXT | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#48](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/48) | #5 | [P05] parte 1: cardápio, consumo e disponibilidade no domínio | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#49](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/49) | #7 | [P07] parte 1: denominação, estado e limite do crédito no domínio | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#50](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/50) | #9 | [P09] parte 1: tabela de transições de estado (ADR 0008) | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#51](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/51) | #14 | [P14] parte 1: spec e regra de reabastecimento | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#52](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/52) | #33 | Spec da interface web de demonstração | Kiro Agent | romulorjr | pedro-henryk |
| 30/11/2026 | [#54](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/54) | #4 | [P04] parte 3a: unidade de trabalho e repositories | Kiro Agent | romulorjr | pedro-henryk |
| 01/12/2026 | [#55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55) | #4 | [P04] parte 3b: `create_app` abre e inicializa o banco (fecha a #4) | Kiro Agent | romulorjr | rodr1gofm |
| 01/12/2026 | [#56](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/56) | #35, #24 | Roteiro do vídeo e checklist de entrega | Kiro Agent | romulorjr | pedro-henryk, rodr1gofm |
| 01/12/2026 | [#57](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/57) | #18, #23 | `ERRO_HTTP` aprovado; papéis e regras da fase de revisão; segundo agente (Claude) registrado; Rodrigo na revisão; revisores de #32 a #56; roteiro do vídeo no CONTEXT; matriz com os PRs mesclados | Kiro Agent | romulorjr (decisões) | pedro-henryk |
| 03/12/2026 | [#58](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/58) | #5 | [P05] parte 2: tabela de preços e `GET /produtos` (fecha a #5) | Kiro Agent | romulorjr | pedro-henryk |
| 03/12/2026 | [#61](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/61) | #9 | [P09] parte 2: regra do pedido no domínio | Kiro Agent | romulorjr | pedro-henryk |
| 03/12/2026 | [#62](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/62) | #9 | [P09] parte 3 (tabela e repository do pedido): mesclado por engano na branch do #60, não em `main`; desfeito por force push por decisão do responsável e substituído pelo [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68) | Kiro Agent | romulorjr | Mesclado sem aprovação; desfeito |
| 04/12/2026 | [#59](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/59) | #7 | [P07] parte 2: `POST /credito` e `GET /status` (fecha a #7) | Kiro Agent | romulorjr | pedro-henryk |
| 04/12/2026 | [#69](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/69) | #35 | Roteiro do vídeo dividido entre os cinco integrantes, com tempos, comandos e respostas esperadas | Kiro Agent | romulorjr (decisões) | pedro-henryk |
| 04/12/2026 | [#70](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/70) | #3 | Teto `opentelemetry-api<1.46`: a versão 1.46.0, dependência indireta do FastAPI, quebrava toda requisição e deixou a CI de `main` vermelha; adendo ao ADR 0006 | Kiro Agent | romulorjr | pedro-henryk |
| 07/12/2026 | [#60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60) | #8 | [P08] `POST /troco` (fecha a #8), de novo só o troco depois do force push que desfez o #62 | Kiro Agent | romulorjr | pedro-henryk |
| 07/12/2026 | [#71](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/71) | #35 | Roteiro do vídeo em formato de teleprompter: tutorial para rodar a aplicação na gravação e, por bloco, tela e fala | Kiro Agent | romulorjr | BrunoKraker, pedro-henryk |
| 08/12/2026 | [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68) | #9 | [P09] parte 3: tabela e repository do pedido (substitui o #62) | Kiro Agent | romulorjr | BrunoKraker |
| 08/12/2026 | [#63](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/63) | #9 | [P09] parte 4: `POST /pedidos`. Mesclado na base empilhada, não em `main`; chega a `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | Kiro Agent | romulorjr | pedro-henryk (BrunoKraker comentou a revisão) |
| 08/12/2026 | [#64](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/64) | #10 | [P10] conclusão do preparo e `GET /pedidos/{id}`. Idem: em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | Kiro Agent | romulorjr | pedro-henryk |
| 08/12/2026 | [#65](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/65) | #11 | [P11] cancelamento. Idem: em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | Kiro Agent | romulorjr | pedro-henryk |
| 08/12/2026 | [#66](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/66) | #13 | [P13] `POST /operador/manutencao`. Idem: em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | Kiro Agent | romulorjr | pedro-henryk (BrunoKraker comentou a revisão) |
| 08/12/2026 | [#67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67) | #6 | [P06] `GET /operador/estoque` e alertas. Idem: em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | Kiro Agent | romulorjr | pedro-henryk |
| 08/12/2026 | [#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72) | #24 | README: comandos de Windows verificados em pasta limpa (Windows 11, Python 3.12.7) | BrunoKraker | BrunoKraker | pedro-henryk, romulorjr |
| 09/12/2026 | [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | #6, #9, #10, #11, #13 | Consolida em `main` o lote 2 (conteúdo de #63 a #67, já revisado) | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#74](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/74) | #14 | [P14] parte 2: `POST /operador/estoque/reabastecer` | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75) | #15 | [P15] limpeza obrigatória (RN07) e `POST /operador/limpeza` | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#76](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/76) | #16 | [P16] `PUT /operador/produtos/{id}/preco` | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#77](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/77) | #17 | [P17] `GET /operador/relatorio` por período | Kiro Agent | romulorjr | pedro-henryk |
| 09/12/2026 | [#78](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/78) | #36 | Teste de pedidos concorrentes com conexões independentes | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79) | #19 | [P19] testes de reinício e recuperação | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#80](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/80) | #21 | Coleção Postman e teste de contrato do OpenAPI | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#81](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/81) | #20 | Critérios de caixa-preta de RN01 a RN12 e teste de referências | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#82](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/82) | #34 | Documento de projeto (E04) atualizado ao código final | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83) | #33 | Página `/demo/`, área do cliente | Kiro Agent | romulorjr | BrunoKraker |
| 09/12/2026 | [#84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) | #33 | Página `/demo/`, área do operador | Kiro Agent | romulorjr | BrunoKraker |
| 12/12/2026 | [#86](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/86) | #23 | Rascunho da declaração de Rômulo (E06), a confirmar por ele | Kiro Agent | romulorjr | pedro-henryk |
| 12/12/2026 | [#87](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/87) | #23 | Declaração de Pedro (E06) | Kiro Agent, romulorjr | PR aberto por pedro-henryk | romulorjr |
| 12/12/2026 | [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) | #33 | Página `/demo/` com visual de máquina de café, para o vídeo | Kiro Agent | romulorjr | pedro-henryk |
| 12/12/2026 | [#89](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/89) | #23, #24, #33 | Estado final no CONTEXT e na matriz depois do #88; registro de mudanças de #73 a #88; data da decisão do #88 corrigida para 12/12 | Kiro Agent | romulorjr | Pendente |

## Declarações individuais (E06)
Cada integrante preenche a própria seção com poucas linhas: módulos, testes e revisões, com links para PRs. Desde 30/11/2026 cada um tem uma página com o modelo completo em [docs/contribuicoes/](contribuicoes/README.md); a seção abaixo resume e liga para ela.

### Bruno de Andrade Gama Kraker
A preencher pelo integrante.

### Pedro Henryk Bezerra Souza
A preencher pelo integrante.

### Rodrigo Franco de Moraes
A preencher pelo integrante.

### Rômulo Maurício Fonseca Júnior
A preencher pelo integrante.

### Thales Iamamura
A preencher pelo integrante.
