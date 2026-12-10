# Contribuição individual — Rômulo Maurício Fonseca Júnior

Entrega E06 (declaração de contribuição individual) e evidência para a E05 (histórico de contribuições). Issue [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23).

> **Rascunho de 10/12/2026**, escrito pelo agente Kiro a pedido de Rômulo, a partir do histórico do GitHub (commits, PRs, revisões, issues) e das decisões registradas no CONTEXT e nos ADRs. **Rômulo lê, corrige o que não for verdade e marca a confirmação no fim.** Até lá, esta página não vale como declaração ([contribuições](../contributions.md)).

- Conta GitHub: [romulorjr](https://github.com/romulorjr)
- Papel no grupo: responsável pelo projeto e dono do repositório. Planejamento, decisões de produto e de escopo, configuração do GitHub, condução do agente Kiro e da fila de merge.

## Declaração (poucas linhas, como pede o PDF)
Fui o responsável pelo projeto. Fiz o planejamento inicial (requisitos, plano de projeto, ADR 0001, matriz de rastreabilidade, as 24 issues do plano e o script de configuração do GitHub) e tomei as decisões de produto e de escopo registradas no CONTEXT e nos ADRs 0002 a 0007. Configurei a proteção da `main` (ruleset com PR, CI e uma aprovação obrigatórios). O código, os testes e a maior parte da documentação foram gerados pelo agente Kiro em sessões que eu abri e dirigi; eu não escrevi o código à mão, e a revisão do código foi feita pelos outros integrantes. Coordenei essas revisões e conduzi a fila de merge até a `main` final, com 674 testes e 100% de cobertura de linhas e ramos.

## Evidências
Cada linha tem um link verificável. O docente cruza esta lista com o histórico do Git.

### Issues de que fui responsável
| Issue (título no GitHub) | O que entreguei | PR ou registro |
|---|---|---|
| [#1](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/1) a [#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24) (plano do projeto, [P01] a [P24]) | Criei as 24 issues do plano em 14/10, com requisitos, milestones e critérios de aceite | [#25](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/25) |
| [#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27) Apply protection of main as a single ruleset | Criei o ruleset 28239929 em 27/11 e o atualizei em 29/11 (alvo `main`, PR obrigatório, check `testes-e-analise`, 1 aprovação, sem bypass), removi a proteção clássica e fechei a issue depois de conferir | [configuração do GitHub](../configuracao-github.md) |
| [#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31) M1 re-scope | Decidi mover a #4 e a #18 de M1 para M2 em 28/11 | [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) |
| [#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37) Re-escopo da RN07 | Aprovei passar a limpeza obrigatória da [P10] para a [P15] em 30/11 | [#39](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/39), [#75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75) |
| [#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33) Interface web de demonstração | Decidi que a interface faz parte do produto final, com a API como prioridade e sem regra de negócio no navegador (30/11) | [#52](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/52), [#83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83), [#84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) |
| [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) httpx2 no TestClient | Decidi deixar em M4, com prioridade baixa, e só agir se o aviso virar erro (28/11) | — |

### PRs de que fui autor
O GitHub mostra 50 PRs abertos pela minha conta. Só o [#25](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/25) tem commits meus; os outros 49 foram abertos pelo agente Kiro em sessões que eu abri, com commits de autor `Kiro Agent`. Eu pedi o trabalho, decidi o escopo e acompanhei; o código foi revisado e aprovado por outro integrante antes de entrar em `main` (exceções na seção "Incidentes de processo").

| PR | Arquivos ou módulos principais | Testes |
|---|---|---|
| [#25](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/25) | Meus commits de 14/10: `docs/requisitos.md`, `docs/plano-de-projeto.md`, `docs/adr/0001-escolha-da-stack.md`, `docs/rastreabilidade.md`, `docs/CONTEXT.md`, README, templates de issue e PR, `.github/repository-setup.json`, `scripts/configure-github.ps1` | — |
| [#26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26), [#28](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/28) | Relatório de estado, governança, specs de #2 e #3 (agente) | — |
| [#29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29), [#70](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/70) | Aplicação base e CI `testes-e-analise`; teto do `opentelemetry-api` que consertou a CI em 04/12 (agente) | `tests/unit/test_architecture.py`, `test_ci_scripts.py` |
| [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32), [#41](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/41), [#45](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/45), [#54](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/54), [#55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55) | Contrato de erros (#18) e persistência (#4): SQLite, migrações, unidade de trabalho (agente) | `test_error_contract.py`, `test_database.py`, `test_migrations.py`, `test_unit_of_work.py`, `test_app_database.py` |
| [#40](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/40), [#46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46) | Operador: configuração, relógio, token JWT e login (#12) (agente) | `test_auth.py`, `test_operator_auth.py` |
| [#48](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/48), [#58](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/58), [#49](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/49), [#59](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/59), [#60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60) | Cardápio (#5), crédito (#7) e troco (#8) (agente) | `test_catalog.py`, `test_menu_api.py`, `test_credit.py`, `test_credit_api.py`, `test_change_api.py` |
| [#50](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/50), [#61](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/61), [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68), [#63](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/63), [#64](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/64), [#65](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/65) | Estados, pedido (#9), conclusão do preparo (#10), cancelamento (#11) (agente) | `test_state.py`, `test_order.py`, `test_orders.py`, `test_orders_api.py`, `test_preparation_api.py`, `test_cancel_api.py` |
| [#66](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/66), [#67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67), [#51](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/51), [#74](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/74), [#75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75), [#76](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/76), [#77](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/77) | Manutenção (#13), estoque (#6), reabastecimento (#14), limpeza (#15), preço (#16), relatório (#17) (agente) | `test_maintenance_api.py`, `test_stock_api.py`, `test_refill_api.py`, `test_cleaning_api.py`, `test_price_update_api.py`, `test_report_api.py` |
| [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) | Consolidação em `main` do conteúdo de #63 a #67 (agente, a meu pedido) | os mesmos dos PRs consolidados |
| [#78](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/78), [#79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79), [#81](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/81) | Concorrência (#36), reinício (#19), critérios de caixa-preta (#20) (agente) | `test_order_concurrency.py`, `test_restart_recovery.py`, `test_docs_references.py` |
| [#83](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/83), [#84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) | Página `/demo/`, cliente e operador (#33) (agente) | `test_demo_page.py` |
| [#38](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/38), [#39](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/39), [#42](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/42), [#43](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/43), [#44](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/44), [#47](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/47), [#52](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/52), [#56](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/56), [#57](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/57), [#69](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/69), [#71](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/71), [#80](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/80), [#82](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/82) | Kickoff, divisões de issue, specs, contratos, OpenAPI e Postman, documento de projeto, roteiro do vídeo (agente) | `test_openapi_contract.py`, `test_postman_collection.py` |

### Revisões que fiz
| PR revisado | Data | Tipo | Principal observação |
|---|---|---|---|
| [#29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29) | 29/11/2026 | comentário | "revisado" |
| [#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72) (BrunoKraker) | 08/12/2026 | aprovação | comandos de Windows do README verificados pelo Bruno |
| [#85](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/85) (BrunoKraker) | 09/12/2026 | aprovação, depois descartada pelo GitHub | declaração do Bruno |

Os PRs abertos pela minha conta eu não podia aprovar (o ruleset exige a aprovação de outra pessoa). A revisão deles foi de pedro-henryk, BrunoKraker, rodr1gofm e t-iamamura.

### Outras contribuições
| Contribuição | Link |
|---|---|
| Decisões de 25 e 26/11: replanejamento em M1–M5, sem a branch `develop`, requisitos D-4a a D-4f, persistência opção A (ADR 0002 aceito), erros (ADR 0003), JWT do operador (ADR 0004), dinheiro em centavos (ADR 0005), licença MIT | [#26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26), [ADRs](../adr/README.md) |
| Aceite da estratégia de testes (ADR 0006) e das specs de #2 e #3 (27/11); saída monetária (ADR 0007) e interpretações da #18 (29/11) | [#29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29), [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) |
| Decisões de 30/11: `GET /status` na #7, `GET /pedidos/{id}` na #10, instantes com −03:00, módulo `services/preparation.py`, interface no produto final | [#47](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/47) |
| Decisões da fase de revisão (01 a 04/12): `ERRO_HTTP` aprovado, papéis de revisão, Rodrigo no rodízio, integrantes aprovam e não clicam em merge, 674 testes como número oficial, vídeo dividido entre os cinco | [#57](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/57), [#69](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/69) |
| Decisão de 03/12: desfazer o merge do [#62](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/62) na base do #60 (force push) e revisar o mesmo código de novo no [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68) | [#68](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/68) |
| Decisão de 09/12: levar o lote 2 para `main` num PR só, acima do limite de 400 linhas, porque cada parte já tinha sido revisada | [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) |
| Configuração do GitHub: `configure-github.ps1 -Apply` (labels, milestones e vínculos, 29/11) e ruleset da `main` (29/11, 13:20) | [configuração do GitHub](../configuracao-github.md) |
| Merges em `main`: todos saíram da minha conta, feitos por mim ou pelo agente Kiro em sessões que abri, depois da aprovação de outro integrante e da CI verde | [PRs fechados](https://github.com/romulorjr/Engenharia-de-Sistemas/pulls?q=is%3Apr+is%3Aclosed) |
| Vídeo (E07): apresento os blocos 1 (abertura) e 8 (uso de agentes de IA, rastreabilidade e encerramento) | [roteiro](../video/roteiro.md) |

### Incidentes de processo
Registro aqui o que aconteceu pela minha conta fora da regra, com a correção:
- **26/11:** [#26](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/26), [#28](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/28) mesclados sem revisão, antes de a `main` ter proteção. Registrado como lacuna de governança em [contribuições](../contributions.md); a proteção foi aplicada em 29/11 ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27)).
- **08/12:** [#63](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/63), [#64](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/64), [#65](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/65), [#66](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/66), [#67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67) mesclados nas bases empilhadas, e não em `main`. Nada se perdeu; o conteúdo, já revisado, entrou em `main` pelo [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73).

## Uso de agente de IA
Usei o agente **Kiro** durante todo o projeto. Em sessões que eu abri, ele escreveu o código, os testes e a maior parte da documentação (307 commits com autor `Kiro Agent` em `main`), abriu 49 dos PRs pela minha conta, manteve a issue [#53](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/53) com o estado da fila e fez a maior parte dos merges, sempre depois da aprovação de outro integrante e da CI verde.

O que eu fiz sobre o que ele gerou:
- defini o escopo e respondi às decisões que ele levantou (persistência, erros, autenticação, dinheiro, estados, prazos, divisão dos PRs);
- recusei ou mudei propostas: por exemplo, a separação de novo do #60 e do #68 depois do merge do #62 na base, a consolidação do lote 2 no #73, a correção do número de testes para 674 e o formato de teleprompter do roteiro do vídeo;
- não revisei o código linha a linha: a revisão técnica ficou com pedro-henryk, BrunoKraker, rodr1gofm e t-iamamura, que aprovaram os PRs.

## Como conferir
```bash
git log --author="romulorjr" --no-merges --oneline          # meus commits (14/10)
git log --author="romulorjr" --merges --oneline | wc -l     # merges feitos pela minha conta
git log --author="Kiro Agent" --oneline | wc -l             # commits do agente Kiro
gh api "repos/romulorjr/Engenharia-de-Sistemas/pulls?state=all&per_page=100" --jq '.[] | select(.user.login=="romulorjr") | [.number, .title] | @tsv'
```

## Confirmação
- [ ] Conferi que cada item acima tem link e corresponde ao histórico do Git.
- [ ] Data da última revisão desta declaração: _DD/MM/2026_
