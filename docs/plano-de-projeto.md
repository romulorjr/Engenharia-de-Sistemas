# Plano de projeto

Base: [contexto](CONTEXT.md), [especificação](../ESI%20-%20projeto%20maquina-cafe.pdf), [requisitos](requisitos.md) e [ADR](adr/0001-escolha-da-stack.md). Criado em 14/10/2026; atualizado em 25/11/2026 com o [replanejamento aprovado](#replanejamento-aprovado-em-25112026) e o novo [fluxo de branches](#branches-commits-e-prs); [situação final](#situação-final) em 14/12/2026.

## Objetivo e estratégia
Entregar um MVP de uma máquina de café como API REST persistente, cobrindo RN01–RN12, com testes e documentação. Começar por um fluxo vertical: cardápio → crédito → pedido → preparo → troco. Acrescentar operador e relatórios sem concentrar regras nos controllers. Em 14/10/2026 nenhuma funcionalidade estava implementada; o resultado está na [situação final](#situação-final).

## Situação final
Atualizado em 14/12/2026. As seções seguintes são o histórico do planejamento e foram mantidas; onde uma afirmação antiga deixou de valer, há uma nota ou a marcação foi revisada.

- **Código:** completo em `main`. As regras RN01 a RN12 e as 14 rotas do PDF estão implementadas e testadas; o último PR que mudou o código da aplicação (`src/`) é o [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) (`cdb37c2`, 12/12/2026). Última CI verde de `main`: commit `3d0c2a1`, [run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676), com 674 testes (397 unitários, 277 de integração), 100% de linhas (1437/1437) e de ramos (168/168), Ruff sem erros, Radon com média A (1,79) e MI A nos 56 módulos ([relatório de qualidade](quality-report.md)).
- **Milestones:** as issues de M2 e M3 estão todas fechadas; as últimas fecharam em 09/12, depois dos vencimentos de 01/12 e 03/12. Em M1 só a #1 continua aberta (governança, até a entrega). Em M4 só a #30, adiada pela decisão de 28/11. Em M5 a #33 fechou em 09/12, e a #23, a #24 e a #35 continuam abertas. Os cinco milestones continuam abertos no GitHub.
- **Linha de corte:** não foi usada; nenhuma regra ficou de fora.
- **Governança:** `main` é protegida desde 29/11/2026 pelo ruleset "Proteção da Main" (sem bypass, 1 aprovação, check `testes-e-analise` obrigatório com a branch atualizada), e as labels do plano foram aplicadas em 29/11 ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27), [configuração do GitHub](configuracao-github.md)).
- **Entregas:** E02 (API com Swagger, OpenAPI e Postman), E03 (relatório de qualidade final) e E04 (documento de projeto conferido com o código) prontas. E01 tem o README final, mas o ensaio em pasta limpa não foi registrado. E05 fica com a equipe e E06 com cada integrante. E07 não tem vídeo publicado. Situação por artefato no [checklist de entrega](entrega/checklist.md).
- **Distribuição do trabalho:** a coluna "Responsável" do quadro por título nunca foi preenchida. Pela decisão de 01/12/2026, a participação dos integrantes passou a ser revisão, teste local e aprovação dos PRs ([contribuições](contributions.md#fase-de-revisão-e-validação-desde-01122026)); cada um descreve a própria participação na declaração individual.

## Cronograma e milestones
Datas em 2026, America/Sao_Paulo. O PDF define grupos 12–16/10, infraestrutura 19–25/10, cardápio/estoque/crédito 26/10–01/11, transações 02–29/11 e fechamento/documentação/vídeo 03/11–08/12. A sobreposição de documentação é mantida. Checkpoint 18/11 e entrega 09/12 são datas confirmadas; subdivisões abaixo são planejamento interno, não novos prazos do docente.

| Milestone | Período | Vencimento | Resultado |
|---|---|---|---|
| Fase 1 – Infra | 19–25/10 | 2026-10-25 | Documentação, ambiente, CI e persistência inicial. |
| Fase 2 – Cardápio/Estoque/Crédito | 26/10–01/11 | 2026-11-01 | Cardápio, estoque, crédito, troco e autenticação básica. |
| Fase 3 – Pedidos/Transações | 02–18/11 | 2026-11-18 | Pedidos atômicos, preparo, cancelamento e checkpoint em 18/11. |
| Fase 4 – Operador/Manutenção | 19–29/11 | 2026-11-29 | Limpeza, reposição, manutenção, preços e relatórios. |
| Fase 5 – Testes/Qualidade | 30/11–02/12 | 2026-12-02 | Consolidação; testes são desenvolvidos desde a infraestrutura. |
| Fase 6 – Documentação/Vídeo | 03/11–08/12 | 2026-12-08 | Documentação contínua, relatórios, declarações e vídeo. |
| Entrega Final | 09/12 | 2026-12-09 | Entrega dos sete artefatos revisados. |

Até 16/10: confirmar papéis e usuários GitHub. Até 18/11: demonstrar o fluxo vertical, apresentar testes disponíveis e riscos. As sete entregas são artefatos, não fases.

Situação em 25/11/2026: nenhum milestone foi criado no GitHub e nenhuma issue de código foi iniciada. As Fases 1–3 venceram sem entregas e o checkpoint de 18/11 passou. O cronograma acima fica como registro histórico, substituído pelo replanejamento abaixo.

## Replanejamento aprovado em 25/11/2026
**Status: aprovado pelo responsável em 25/11/2026 (decisão 1).** Faltam 14 dias para 09/12. Cada milestone termina com um resultado verificável por teste ou demonstração. As datas são planejamento interno; checkpoint e entrega final continuam conforme o PDF.

| Milestone | Período | Vencimento | Issues | Resultado verificável |
|---|---|---|---|---|
| M1 – Base técnica | 26–27/11 | 2026-11-27 | #1, #2, #3, #27 (proteção de `main`), #31 (re-escopo); #4 e #18 movidas para M2 em 28/11 | Aplicação inicia; CI executa pytest com cobertura ≥75%, Ruff e Radon |
| M2 – Fluxo do cliente | 28/11–01/12 | 2026-12-01 | #4, #18 (vindas de M1), #5, #7, #8, #9, #10, #11 | Banco inicializado uma única vez e contrato de erro; exemplo da seção 2 do PDF (cappuccino, R$ 10,00, troco R$ 3,50) reproduzido em teste de integração e no Swagger |
| M3 – Operador e manutenção | 02–03/12 | 2026-12-03 | #12, #6, #13, #15, #14, #16, #17, #19 | Rotas `/operador/*` com token; ciclo de 30 preparos e limpeza; reinício preserva estoque, crédito, estado e pedidos |
| M4 – Qualidade e documentação | 04–06/12 | 2026-12-06 | #20, #21 | Relatório de qualidade, documento de projeto com diagrama, OpenAPI exportado e coleção Postman, declarações |
| M5 – Entrega | 07–09/12 | 2026-12-09 | #23, #24, #33 (extra, prioridade baixa) | Ensaio em ambiente limpo, vídeo de 10–15 min, tag de release |

Congelamento de funcionalidades em 03/12. O período de 04 a 06/12 fica reservado para correções, documentação e ensaio.

Vínculos no GitHub: ver [configuração do GitHub](configuracao-github.md#estado-atual). Uma issue só pode ter um milestone:
- #1 (governança) entra em M1 e fecha com o PR #26.
- #18 entrou em M1 porque o envelope e o mapeamento de erros ([ADR 0003](adr/0003-modelo-de-erros.md)) são base para todas as rotas; em 28/11 foi para M2 junto com a #4 (ver re-escopo abaixo). A validação de cada rota é feita na issue da rota e verificada por `test_error_contract` ao longo de M2–M3.
- #23 entra em M5 (vídeo). As declarações individuais de #23 têm meta interna de 06/12.
- #22 ficou sem milestone e foi fechada em 26/11: o checkpoint aconteceu em 18/11 ([registro](checkpoint-18-11.md)).
- #27 foi criada em 25/11 para a proteção de `main`, que o agente não conseguiu aplicar (HTTP 403), e entrou em M1.
- #30 (httpx2) entrou em M4 em 28/11, com prioridade baixa.

**Regra de re-escopo.** Depois de criados os milestones, nenhuma issue muda de milestone silenciosamente. Se um milestone precisar de re-escopo, abrir uma issue nova descrevendo o que sai, o que entra e o motivo, e registrá-la aqui e no [CONTEXT](CONTEXT.md).

**Re-escopo de M1 em 28/11/2026** ([#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31)). M1 venceu em 27/11 com #2 e #3 prontas (PR #29) e #4 e #18 sem início. O tempo de M1 foi consumido pela aprovação das specs antes do código, pelo retrabalho depois que o PR #28 foi mesclado numa branch já integrada e pela dependência da CI da #3 para verificar qualquer código, já que o ambiente do agente não instala a stack. #4 e #18 passaram para M2, que fica com 8 issues até 01/12. Se M2 atrasar, vale a linha de corte abaixo. Specs de #4 e #18 começaram em 28/11; implementação depois de confirmada a proteção de `main` (#27).

**Ordem e paralelismo.** M1 foi sequencial (#2 → #3). Em M2, #4 e #18 vêm primeiro e são independentes entre si; #5, #7, #8 e #9 dependem de #4. #4 segue o [ADR 0002](adr/0002-persistencia-e-atomicidade.md), aceito em 26/11 (opção A: SQLAlchemy + Alembic). Em M2, #5, #7 e #8 podem andar em paralelo; #9 depende de #5 e #7; #10 de #9; #11 de #10. Em M3, #12 libera as rotas do operador; #13 antecede #14 e #15.

**Linha de corte.** O PDF permite selecionar as regras viáveis no prazo. Se M2 atrasar, a prioridade é:
1. Obrigatório: RN01–RN06, RN11, persistência, contrato de erros, Swagger e testes com cobertura ≥75%.
2. Em seguida: RN07, RN08, RN09 e consulta de estoque (#6, #13, #14, #15).
3. Por último: RN10 alteração de preço (#16) e RN12 relatório (#17).

Qualquer corte será registrado no README, no relatório de qualidade e no vídeo, sem apresentar regra não implementada como entregue.

**Issue fora do novo cronograma.** #22 (checkpoint de 18/11) foi fechada em 26/11 com o registro em [checkpoint-18-11.md](checkpoint-18-11.md). O repositório não guarda o que foi apresentado nem o retorno do docente; o registro, revisado em 14/12/2026, lista o material que existia na data.

**Distribuição.** Cada integrante deve assumir ao menos uma issue de código e revisar ao menos um PR de outra pessoa, para que E05 e E06 reflitam a participação real. A distribuição será registrada nas issues e em [contribuições](contributions.md) (não foi registrada; ver a [situação final](#situação-final)).

## Backlog inicial
Pxx identifica o item do plano; #n identifica a issue real. Milestones M1–M5 aplicados no GitHub em 25/11/2026; labels aplicadas em 29/11/2026. A distribuição de responsáveis por issue não foi registrada ([situação final](#situação-final)).

| Plano | Issue | Requisito | Milestone | Prioridade | Dependências |
|---|---|---|---|---|---|
| P01 | [#1](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/1) Organizar documentação e governança | ENG-DOC | M1 – Base técnica | alta | — |
| P02 | [#2](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/2) Preparar aplicação e dependências reproduzíveis | ENG-INFRA | M1 – Base técnica | alta | P01 |
| P03 | [#3](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/3) Configurar CI, testes e análise estática | ENG-QUAL | M1 – Base técnica | alta | P02 |
| P04 | [#4](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/4) Criar banco, migrações e inicialização idempotente | ENG-PERSIST | M2 – Fluxo do cliente (de M1 em 28/11, #31) | alta | P02 |
| P05 | [#5](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/5) Implementar cardápio e disponibilidade | RN10; CAT01 | M2 – Fluxo do cliente | alta | P04 |
| P06 | [#6](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/6) Consultar estoque e alertas | EST01; RN11 | M3 – Operador e manutenção | alta | P04, P12 |
| P07 | [#7](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/7) Inserir crédito e validar limites | RN01 | M2 – Fluxo do cliente | alta | P04 |
| P08 | [#8](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/8) Devolver troco | RN06 | M2 – Fluxo do cliente | alta | P07 |
| P09 | [#9](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/9) Aceitar pedido e debitar atomicamente | RN02; RN03 | M2 – Fluxo do cliente | alta | P05, P07 |
| P10 | [#10](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/10) Concluir preparo e controlar estados | RN04; RN07 | M2 – Fluxo do cliente | alta | P09 |
| P11 | [#11](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/11) Cancelar pedido sem repor ingredientes | RN05 | M2 – Fluxo do cliente | alta | P10 |
| P12 | [#12](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/12) Autenticar e autorizar operador | RN11 | M3 – Operador e manutenção | alta | P02 |
| P13 | [#13](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/13) Entrar e sair da manutenção | RN08 | M3 – Operador e manutenção | alta | P10, P12 |
| P14 | [#14](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/14) Reabastecer reservatórios | RN09 | M3 – Operador e manutenção | alta | P06, P13 |
| P15 | [#15](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/15) Registrar limpeza obrigatória | RN07 | M3 – Operador e manutenção | alta | P13 |
| P16 | [#16](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/16) Alterar preço de bebida | RN10 | M3 – Operador e manutenção | média | P05, P12 |
| P17 | [#17](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/17) Consultar relatório por período | RN12 | M3 – Operador e manutenção | média | P10, P11, P12, P16 |
| P18 | [#18](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/18) Padronizar validação e erros da API | ENG-API | M2 – Fluxo do cliente (de M1 em 28/11, #31) | alta | P02 (contrato); validação por rota acompanha P05–P17 |
| P19 | [#19](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/19) Validar persistência e recuperação | ENG-PERSIST; RN03; RN04 | M3 – Operador e manutenção | alta | P10, P11, P15 |
| P20 | [#20](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/20) Consolidar testes de caixa-preta e relatório de qualidade | ENG-QUAL; E03 | M4 – Qualidade e documentação | alta | P03, P17, P18, P19 |
| P21 | [#21](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/21) Documentar API, arquitetura e padrões | ENG-DOC; E02; E04 | M4 – Qualidade e documentação | alta | P17, P18 |
| P22 | [#22](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/22) Preparar checkpoint de 18/11 | CHECKPOINT | — (sem milestone; fechada em 26/11) | alta | P08, P10, P11 |
| P23 | [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23) Reunir contribuições, declarações e vídeo | E05; E06; E07 | M5 – Entrega | alta | P20, P21 |
| P24 | [#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24) Auditar e entregar os sete artefatos | E01; E02; E03; E04; E05; E06; E07 | M5 – Entrega | alta | P20, P21, P23 |
| P25 | [#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27) Aplicar proteção da branch main | ENG-QUAL | M1 – Base técnica | alta | — (passo 2 depende de P03) |
| P27 | [#31](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/31) M1 re-scope (2026-11-28) | ENG-DOC | M1 – Base técnica | alta | — |
| P26 | [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) Substituir httpx por httpx2 no TestClient | ENG-QUAL | M4 – Qualidade e documentação | baixa | P03 |
| P29 | [#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34) Documento de projeto e diagrama (E04) | E04 | M4 – Qualidade e documentação | alta | P04, P10, P17 (versão final) |
| P30 | [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) Vídeo de demonstração (E07) | E07 | M5 – Entrega | alta | P11, P17, P20 |
| P31 | [#36](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/36) Testar pedidos concorrentes com conexões independentes | RN02; RN03 | M2 – Fluxo do cliente | alta | P09 |
| P32 | [#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37) Re-escopo: RN07 de P10 para P15 | ENG-DOC | M2 – Fluxo do cliente | alta | — |
| P28 | [#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33) Interface web de demonstração | extra (não exigido pelo PDF) | M5 – Entrega | baixa | P04, P05, P07, P08, P09, P10, P11, P18 |

## Divisão de trabalho — quadro por título (atualizado em 29/11/2026)
**Registro histórico.** Todas as issues de código deste quadro foram fechadas até 09/12/2026; continuam abertas só #23, #24, #30 e #35 ([situação final](#situação-final)). A coluna "Responsável" não foi preenchida.

Revisado em 30/11/2026: divisões aplicadas (#34, #35, #36, #37); [P18] removida (fechada em 30/11, PR #32). Estratégia de início de cada linha em [kickoff](kickoff.md).

Desde o replanejamento, os números das issues não refletem mais a organização original (issues mudaram de milestone e #27–#33 foram criadas depois). **Para dividir o trabalho, a chave é o título da issue**; o número fica só como referência. Este quadro substitui a coluna "Plano" do backlog acima para esse fim.

Critérios do quadro:
- Uma linha por issue aberta que ainda exige trabalho. Ficam de fora as issues só de documentação já feitas ([P01] Organizar documentação e governança (#1); M1 re-scope (2026-11-28) (#31), concluída no PR #32) e a Interface web de demonstração ([#33](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/33)), extra em M5 e bloqueada.
- Ordem: milestone (M2 primeiro) e, dentro dele, ordem de dependência (primeiro as que não dependem de issue aberta).
- Dependências diretas, por título. Além do plano original, toda issue que cria ou altera rota depende de [P18] Padronizar validação e erros da API, porque o envelope de erro, o mapeamento HTTP e o tipo de dinheiro da API vêm dela (ADRs 0003 e 0007).
- Tamanho estimado a partir das specs e critérios de aceite, para um integrante: **S** até meio dia; **M** cerca de um dia; **L** dois dias ou mais.
- "Responsável" é preenchido pelo grupo.

| Título | Número | Milestone | Dependências | Tamanho | Responsável | Regras de negócio cobertas |
|---|---|---|---|---|---|---|
| [P04] Criar banco, migrações e inicialização idempotente | [#4](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/4) | M2 – Fluxo do cliente | — | L |  |  |
| [P05] Implementar cardápio e disponibilidade | [#5](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/5) | M2 – Fluxo do cliente | [P04] Criar banco, migrações e inicialização idempotente (#4); [P18] Padronizar validação e erros da API (#18) | M |  | RN10 |
| [P07] Inserir crédito e validar limites | [#7](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/7) | M2 – Fluxo do cliente | [P04] Criar banco, migrações e inicialização idempotente (#4); [P18] Padronizar validação e erros da API (#18) | M |  | RN01 |
| [P08] Devolver troco | [#8](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/8) | M2 – Fluxo do cliente | [P07] Inserir crédito e validar limites (#7); [P18] Padronizar validação e erros da API (#18) | S |  | RN06 |
| [P09] Aceitar pedido e debitar atomicamente | [#9](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/9) | M2 – Fluxo do cliente | [P05] Implementar cardápio e disponibilidade (#5); [P07] Inserir crédito e validar limites (#7); [P18] Padronizar validação e erros da API (#18) | L |  | RN02, RN03 |
| Testar pedidos concorrentes com conexões independentes | [#36](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/36) | M2 – Fluxo do cliente | [P09] Aceitar pedido e debitar atomicamente (#9) | S |  | RN02, RN03 |
| [P10] Concluir preparo e controlar estados | [#10](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/10) | M2 – Fluxo do cliente | [P09] Aceitar pedido e debitar atomicamente (#9); [P18] Padronizar validação e erros da API (#18) | M |  | RN04 |
| [P11] Cancelar pedido sem repor ingredientes | [#11](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/11) | M2 – Fluxo do cliente | [P10] Concluir preparo e controlar estados (#10); [P18] Padronizar validação e erros da API (#18) | M |  | RN05 |
| [P12] Autenticar e autorizar operador | [#12](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/12) | M3 – Operador e manutenção | [P18] Padronizar validação e erros da API (#18) | M |  | RN11 |
| [P06] Consultar estoque e alertas | [#6](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/6) | M3 – Operador e manutenção | [P04] Criar banco, migrações e inicialização idempotente (#4); [P12] Autenticar e autorizar operador (#12); [P18] Padronizar validação e erros da API (#18) | S |  | RN11 |
| [P13] Entrar e sair da manutenção | [#13](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/13) | M3 – Operador e manutenção | [P10] Concluir preparo e controlar estados (#10); [P12] Autenticar e autorizar operador (#12); [P18] Padronizar validação e erros da API (#18) | M |  | RN08 |
| [P16] Alterar preço de bebida | [#16](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/16) | M3 – Operador e manutenção | [P05] Implementar cardápio e disponibilidade (#5); [P12] Autenticar e autorizar operador (#12); [P18] Padronizar validação e erros da API (#18) | S |  | RN10 |
| [P14] Reabastecer reservatórios | [#14](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/14) | M3 – Operador e manutenção | [P06] Consultar estoque e alertas (#6); [P13] Entrar e sair da manutenção (#13); [P18] Padronizar validação e erros da API (#18) | S |  | RN09 |
| [P15] Registrar limpeza obrigatória | [#15](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/15) | M3 – Operador e manutenção | [P10] Concluir preparo e controlar estados (#10); [P13] Entrar e sair da manutenção (#13); [P18] Padronizar validação e erros da API (#18) | M |  | RN07 |
| [P17] Consultar relatório por período | [#17](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/17) | M3 – Operador e manutenção | [P10] Concluir preparo e controlar estados (#10); [P11] Cancelar pedido sem repor ingredientes (#11); [P12] Autenticar e autorizar operador (#12); [P16] Alterar preço de bebida (#16); [P18] Padronizar validação e erros da API (#18) | M |  | RN12 |
| [P19] Validar persistência e recuperação | [#19](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/19) | M3 – Operador e manutenção | [P10] Concluir preparo e controlar estados (#10); [P11] Cancelar pedido sem repor ingredientes (#11); [P15] Registrar limpeza obrigatória (#15) | M |  | RN03, RN04 |
| Substituir httpx por httpx2 no TestClient (aviso de depreciação do Starlette) | [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) | M4 – Qualidade e documentação | — | S |  |  |
| [P21] Documentar API, arquitetura e padrões | [#21](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/21) | M4 – Qualidade e documentação | [P17] Consultar relatório por período (#17); [P18] Padronizar validação e erros da API (#18) | M |  | — (escopo E02 desde 30/11) |
| Documento de projeto e diagrama (E04) | [#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34) | M4 – Qualidade e documentação | [P04] Criar banco, migrações e inicialização idempotente (#4); [P10] Concluir preparo e controlar estados (#10); [P17] Consultar relatório por período (#17) (só a versão final; rascunho já) | M |  |  |
| [P20] Consolidar testes de caixa-preta e relatório de qualidade | [#20](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/20) | M4 – Qualidade e documentação | [P17] Consultar relatório por período (#17); [P18] Padronizar validação e erros da API (#18); [P19] Validar persistência e recuperação (#19) | M |  | RN01–RN12 (testes de caixa-preta) |
| [P23] Reunir contribuições, declarações e vídeo | [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23) | M5 – Entrega | [P20] Consolidar testes de caixa-preta e relatório de qualidade (#20); [P21] Documentar API, arquitetura e padrões (#21) | M |  | — (escopo E05/E06 desde 30/11) |
| Vídeo de demonstração (E07) | [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) | M5 – Entrega | [P11] Cancelar pedido sem repor ingredientes (#11); [P17] Consultar relatório por período (#17); [P20] Consolidar testes de caixa-preta e relatório de qualidade (#20) (só a gravação; roteiro já) | M |  |  |
| [P24] Auditar e entregar os sete artefatos | [#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24) | M5 – Entrega | [P20] Consolidar testes de caixa-preta e relatório de qualidade (#20); [P21] Documentar API, arquitetura e padrões (#21); [P23] Reunir contribuições, declarações e vídeo (#23); Documento de projeto e diagrama (E04) (#34); Vídeo de demonstração (E07) (#35) | M |  |  |

Notas:
- [P18] Padronizar validação e erros da API está em `main` desde 30/11 (PR #32). [P04] está em implementação pelo agente, em duas partes: esquema e inicialização; unidade de trabalho e integração com a aplicação.
- Rotas sem issue dona no plano original, atribuídas pelo responsável em 30/11/2026: `GET /status` em [P07] Inserir crédito e validar limites (#7) e `GET /pedidos/{id}` em [P10] Concluir preparo e controlar estados (#10).
- Divisões aplicadas em 30/11/2026, pela regra de re-escopo:
  - [P21] fica com E02 (OpenAPI e Postman); E04 foi para Documento de projeto e diagrama (E04) ([#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34)).
  - [P23] fica com E05 e E06; E07 foi para Vídeo de demonstração (E07) ([#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35)).
  - [P09] fica com a aceitação e o teste de reversão; o teste de concorrência foi para Testar pedidos concorrentes com conexões independentes ([#36](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/36)).
  - RN07 (passagem para AGUARDANDO_LIMPEZA na 30ª conclusão) saiu de [P10] e entrou em [P15] ([#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37)); [P10] continua somando 1 ao contador na conclusão.
  - [P04] não foi dividida como issue; o código entra em dois PRs pelo limite de 400 linhas por PR de código.

## Critérios de aceite por issue
Marcação revisada em 14/12/2026: `[x]` só quando a evidência citada está em `main`. Cada "Evidência" cita testes que existem, com os nomes conferidos por `pytest --collect-only`; os nomes planejados em 25 e 26/11 que mudaram na implementação foram trocados pelos reais.

### [#1](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/1) — Organizar documentação e governança
- [x] README, contexto, plano, ADR e templates revisáveis em PR. PRs #25 (14/10) e #26 (26/11); o #26 foi mesclado sem revisão, lacuna registrada em [contribuições](contributions.md#lacuna-de-governança-prs-26-e-28-registrada-em-28112026).
- [x] PDF preservado; nenhuma funcionalidade apresentada como implementada. O PDF não mudou desde o commit `ce5eca4` (14/10/2026), e os documentos só dão como implementado o que está em `main`.

Evidência: PRs #25 e #26; `scripts/kiro/docs_guard.py`. A #1 continua aberta no GitHub até a entrega.

### [#2](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/2) — Preparar aplicação e dependências reproduzíveis
- [x] Aplicação FastAPI inicializa em ambiente limpo com versões fixadas. CI em 27/11, run [46014939322](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46014939322).
- [x] Comandos de instalação e execução comprovados; configuração via ambiente. Linux comprovado na CI; comandos de Windows executados em 08/12/2026 no commit `ff29082`, em pasta limpa ([#72](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/72), README).

Evidência: test_app_startup e demais testes de `tests/integration/test_app_startup.py`; fumaça na CI ([PR #29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29)).

### [#3](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/3) — Configurar CI, testes e análise estática
- [x] PRs executam pytest, cobertura mínima de 75%, Ruff check e format check (mais Radon, camadas e fumaça).
- [x] Relatórios publicados; falhas bloqueiam aprovação, sem ignorar ausência de testes. Relatórios no artefato `relatorios-qualidade`; falha comprovada (run [46015179174](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46015179174)); desde 29/11 o ruleset só deixa mesclar com o check `testes-e-analise` verde (#27).

Evidência: runs [46014939322](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46014939322) (verde) e 46015179174 (vermelho provocado), [PR #29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29); `tests/unit/test_ci_scripts.py`.

### [#4](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/4) — Criar banco, migrações e inicialização idempotente
- [x] Opção de persistência do [ADR 0002](adr/0002-persistencia-e-atomicidade.md) escolhida e ADR aceito antes do código (26/11: opção A).
- [x] Migrações Alembic com `render_as_batch=True`; só `persistence/` importa `sqlalchemy` e `alembic`. `migrations/env.py`; `test_module_respects_layer_imports`.
- [x] Esquema só com máquina e seis reservatórios; cardápio como constantes no código (spec aprovada em 29/11). Migração `0001`; `CARDAPIO` em `domain/catalog.py`. Preços (`0002`, #5) e pedidos (`0003`, #9) entraram depois, nas próprias issues.
- [x] Migrações na inicialização; aviso no log se `WEB_CONCURRENCY` > 1 (ADR 0001, adendo de 29/11). `test_app_lifespan_initializes_database`, `test_startup_warns_when_web_concurrency_above_one`.
- [x] Transações de escrita com `BEGIN IMMEDIATE`; repositories não fazem commit. `test_write_transaction_takes_lock_at_begin`; só `SqlAlchemyUnitOfWork` chama `commit`.
- [x] Estoque inicial cheio apenas na primeira inicialização. `test_initial_state_full_stock`, `test_initialization_idempotent`.
- [x] Migrações reproduzíveis; reiniciar não restaura crédito, estoque ou estado indevidamente. `test_migrations_downgrade_and_upgrade`, `test_restart_preserves_state`.

Evidência: PRs #41, #45, #54 e #55; `tests/integration/test_database.py`, `test_migrations.py`, `test_unit_of_work.py` e `test_app_database.py`.

### [#5](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/5) — Implementar cardápio e disponibilidade
- [x] Cinco receitas, preços e tempos exatamente como no PDF. `test_menu_recipes_match_pdf`, `test_price_migration_seeds_pdf_prices`, `test_menu_endpoint_lists_five_drinks`.
- [x] Disponibilidade considera ingredientes da receita e copo; açúcar escolhido é validado no pedido. `test_availability_ingredient_boundaries`, `test_availability_zero_cups_makes_all_unavailable`, `test_consumption_rejects_sugar_outside_0_to_3`.
- [x] D-Q3: `disponivel: true` quando há estoque para uma unidade (água, café, leite, chocolate e açúcar da receita, açúcar da receita = 0 g) e ao menos 1 copo; crédito e estado da máquina não entram no cálculo. Descrição igual à de `GET /produtos` em `docs/api/openapi.yaml`. `test_availability_ignores_sugar_stock`, `test_menu_availability_ignores_state_and_credit`; a descrição do `/openapi.json` gerado é igual à do contrato (conferido em 14/12/2026).

Evidência: `tests/unit/test_catalog.py`, `tests/integration/test_menu_api.py` e `test_prices.py` (PRs #48 e #58).

### [#6](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/6) — Consultar estoque e alertas
- [x] Seis reservatórios com capacidades e unidades do PDF. `test_stock_capacities_match_pdf`, `test_stock_endpoint_pdf_example`; as unidades (ml, g, unidades) ficam no domínio e nas mensagens, e a resposta traz só os números.
- [x] Alerta estritamente abaixo do limiar; rota exige token. `test_stock_alert_boundaries`, `test_stock_requires_token`.

Evidência: `test_stock_alert_boundaries` e `tests/integration/test_stock_api.py` (PR #67, em `main` pelo #73).

### [#7](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/7) — Inserir crédito e validar limites
- [x] Crédito só em PRONTA: PREPARANDO → 409 `MAQUINA_OCUPADA`; MANUTENCAO/AGUARDANDO_LIMPEZA → 503 (D-4a). `test_credit_rejected_outside_pronta`, `test_post_credito_state_errors`.
- [x] Inserção que excederia R$ 50,00 é rejeitada inteira, sem aceitação parcial (D-4b). `test_credit_limit_boundaries`, `test_post_credito_limit_error`.
- [x] Valores em reais com até duas casas; mais casas → 400 (D-4e). `test_post_credito_validation_errors` (`CASAS_DECIMAIS`), `test_money_api_input_rejected`.
- [x] D-Q7: inserção que excederia R$ 50,00 → 400 `LIMITE_CREDITO_EXCEDIDO`, saldo inalterado. `test_post_credito_limit_error`.
- [x] Aceita apenas 50, 100, 200, 500, 1000 e 2000 centavos. `test_accepted_denominations`, `test_rejected_denominations`, `test_post_credito_denomination_error`.
- [x] Acúmulo máximo de 5000 centavos; entrada rejeitada não altera saldo. `test_credit_limit_boundaries`, `test_post_credito_limit_error`, `test_post_credito_validation_errors`.

Evidência: `tests/unit/test_credit.py`, `test_guards.py` e `tests/integration/test_credit_api.py` (PRs #49 e #59).

### [#8](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/8) — Devolver troco
- [x] Devolve todo saldo e zera crédito em uma transação, em qualquer estado. `test_devolver_troco_in_any_state`, `test_change_returns_all_credit_and_zeroes_it`, `test_change_all_states`.
- [x] Solicitações concorrentes não devolvem o mesmo saldo duas vezes. `test_change_concurrent_requests_return_credit_once`.

Evidência: `tests/unit/test_credit.py` e `tests/integration/test_change_api.py` (PR #60).

### [#9](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/9) — Aceitar pedido e debitar atomicamente
- [x] `test_order_rollback_on_midway_failure`: falha injetada após o débito deixa saldo, estoque, estado e pedidos inalterados (ADR 0002).
- [x] Exige PRONTA, crédito e estoque inclusive açúcar de 0 a 3 porções e um copo. `test_accept_order_check_order`, `test_accept_order_credit_boundary`, `test_accept_order_stock_boundaries`, `test_create_order_domain_errors`, `test_create_order_without_stock`, `test_create_order_validation_errors`.
- [x] Debita e cria pedido em uma transação; falha reverte tudo. `test_create_order_pdf_example`, `test_create_order_debits_only_recipe_items`, `test_order_rollback_on_midway_failure`. (O teste de dois pedidos concorrentes foi para [#36](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/36) em 30/11.)

Evidência: `tests/unit/test_order.py`, `tests/integration/test_orders.py` e `test_orders_api.py` (PRs #50, #61, #68 e #63, este em `main` pelo #73).

### [#10](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/10) — Concluir preparo e controlar estados
- [x] Relógio substituível em testes; duração respeita receita, sem esperas reais nos testes. `FakeClock`; `test_update_before_deadline_keeps_preparing`, `test_update_at_deadline_concludes`, `test_get_order_status_follows_clock`; nenhum teste usa `sleep`.
- [x] Conclusão ocorre uma única vez, inclusive após reinício; o contador sobe 1 por conclusão. `test_update_is_idempotent`, `test_repeated_reads_count_completion_once`, `test_completion_after_restart`, `test_restart_after_deadline_concludes_once`. (A passagem para AGUARDANDO_LIMPEZA na 30ª conclusão foi para [P15] em 30/11, [#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37).)

Evidência: `tests/unit/test_preparation.py` e `tests/integration/test_preparation_api.py` (PR #64, em `main` pelo #73).

### [#11](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/11) — Cancelar pedido sem repor ingredientes
- [x] `test_cancel_rollback_on_midway_failure`: falha injetada após a restituição deixa pedido EM_PREPARO e saldo inalterado (ADR 0002).
- [x] Restituição usa o preço cobrado no pedido; saldo nunca passa de R$ 50,00 (D-4b). `test_cancel_uses_charged_price`, `test_refund_never_exceeds_limit`.
- [x] D-Q8: cancelar pedido CONCLUIDO ou CANCELADO → 409 `PEDIDO_NAO_CANCELAVEL`; saldo, estoque e estado inalterados. `test_cancel_after_completion_changes_nothing`, `test_cancel_twice_refunds_once`, `test_cancel_domain_rejects_finished_orders`.
- [x] Só EM_PREPARO cancela; preço cobrado retorna uma única vez ao saldo. `test_cancel_twice_refunds_once`, `test_cancel_domain_refunds_price`.
- [x] Ingredientes não retornam; cancelamento não conta como conclusão; corrida com término é testada. `test_cancel_refunds_price_without_restoring_stock`, `test_cancelled_order_never_completes`, `test_cancelled_order_is_not_concluded`, `test_cancel_race_with_completion`.

Evidência: `tests/unit/test_order_cancel.py` e `tests/integration/test_cancel_api.py` (PR #65, em `main` pelo #73).

### [#12](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/12) — Autenticar e autorizar operador
- [x] JWT HS256 com validade de 1 hora; `OPERADOR_USUARIO`, `OPERADOR_SENHA` e `JWT_SECRET` por ambiente (D-4d, [ADR 0004](adr/0004-autenticacao-operador-jwt.md)). `test_login_issues_hs256_token_valid_for_one_hour`, `test_settings_lists_every_missing_required_variable`.
- [x] Token ausente, inválido ou expirado → 401 `NAO_AUTORIZADO`; credenciais erradas → 401 `CREDENCIAIS_INVALIDAS`. `test_protected_route_without_valid_token_returns_401`, `test_protected_route_accepts_token_until_it_expires`, `test_login_with_wrong_credentials_returns_401`.
- [x] Credenciais por ambiente, sem valores reais no repositório. `.env.example` só tem valores de exemplo; `test_secrets_never_reach_logs_or_bodies`.
- [x] Login emite token; operações de operador rejeitam token ausente/inválido; política de expiração documentada. `test_login_returns_bearer_token_and_expiry`; ADR 0004 e README.

Evidência: `tests/unit/test_auth.py`, `test_config.py` e `tests/integration/test_operator_auth.py` (PRs #40 e #46).

### [#13](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/13) — Entrar e sair da manutenção
- [x] Transição inválida → 409 `ESTADO_INVALIDO` (D-4f). `test_maintenance_invalid_transitions_api`.
- [x] Entrada somente em PRONTA ou AGUARDANDO_LIMPEZA. `test_enter_maintenance_from_allowed_states`, `test_enter_maintenance_rejected`.
- [x] Saída preserva limpeza pendente; transições inválidas não alteram estado. `test_exit_maintenance_preserves_pending_cleaning`, `test_exit_with_pending_cleaning_api`, `test_maintenance_invalid_transitions_api`.

Evidência: `tests/unit/test_maintenance.py` e `tests/integration/test_maintenance_api.py` (PR #66, em `main` pelo #73).

### [#14](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/14) — Reabastecer reservatórios
- [x] Fora de MANUTENCAO → 409 `ESTADO_INVALIDO` (D-4f); acima da capacidade → 422 `CAPACIDADE_EXCEDIDA`. `test_refill_rejected_outside_maintenance`, `test_refill_capacity_boundaries`, `test_refill_endpoint_errors`.
- [x] Exige manutenção e operador; quantidades/unidades válidas. `test_refill_endpoint_errors` (401 sem token), `test_refill_validation_errors`, `test_refill_rejects_non_positive_quantity`.
- [x] Limite máximo aceito; excesso rejeitado sem modificação parcial. `test_refill_capacity_boundaries`, `test_refill_endpoint_errors`.

Evidência: `tests/unit/test_refill.py` e `tests/integration/test_refill_api.py` (PRs #51 e #74).

### [#15](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/15) — Registrar limpeza obrigatória
- [x] Fora de MANUTENCAO → 409 `ESTADO_INVALIDO` (D-4f). `test_register_cleaning_rejected_outside_maintenance`, `test_cleaning_errors`.
- [x] Somente em manutenção; zera contador e pendência. `test_register_cleaning_in_maintenance`, `test_cleaning_cycle`.
- [x] Permanece em manutenção até saída explícita; bloqueia pedido após 30 conclusões. `test_cleaning_cycle` (503 `LIMPEZA_PENDENTE` depois da 30ª conclusão), `test_exit_without_cleaning_keeps_pending`.
- [x] RN07 (desde 30/11, [#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37)): `estado_apos_conclusao` devolve AGUARDANDO_LIMPEZA na 30ª conclusão desde a última limpeza; testes da 29ª e da 30ª conclusão. `test_estado_apos_conclusao_requires_cleaning_at_30`, `test_29th_completion_returns_to_pronta`.

Evidência: `test_cleaning_cycle` e os demais testes de `tests/integration/test_cleaning_api.py` (PR #75).

### [#16](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/16) — Alterar preço de bebida
- [x] Preço em reais com até duas casas e maior que zero (D-4e); sem restrição de estado (D-4f). `test_validar_preco`, `test_price_update_validation_errors`, `test_price_update_in_any_state`.
- [x] Operador altera para valor positivo, com precisão monetária documentada. `test_price_update_and_snapshot`; README e `docs/api/openapi.yaml`.
- [x] Pedidos anteriores preservam preço cobrado para cancelamentos e relatórios. `test_price_update_and_snapshot`, `test_cancel_uses_charged_price`, `test_report_counts_only_concluded_by_charged_price`.

Evidência: `test_price_update_and_snapshot` e os demais testes de `tests/integration/test_price_update_api.py` (PR #76).

### [#17](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/17) — Consultar relatório por período
- [x] Parâmetros `from` e `to` obrigatórios, ISO 8601, ambos inclusivos; ausente ou inválido → 400; documentados no OpenAPI (D-4c). `test_report_invalid_input`, `test_report_period_limits_are_inclusive`, `test_openapi_documents_report`.
- [ ] D-Q6: com ou sem fuso; sem fuso = America/Sao_Paulo (UTC−03:00); `Z` e deslocamentos aceitos; data sem hora → 400; `from` > `to` → 400; só CONCLUIDO, pelo instante de conclusão. Descrição e exemplos iguais aos de `docs/api/openapi.yaml`. O comportamento está testado (`test_report_period_timezones`, `test_parse_instant_accepted_formats`, `test_parse_instant_rejects_invalid`, `test_report_rejects_inverted_period`, `test_sales_report_period_and_cancellations`). Fica desmarcado porque o `/openapi.json` gerado descreve a rota com outras palavras e repete em `to` os exemplos de `from` ([relatório de qualidade](quality-report.md), seção 6).
- [x] Totais e quantidades geral e por bebida; cancelados excluídos. `test_sales_report_period_and_cancellations`, `test_report_counts_only_concluded_by_charged_price`.
- [x] Limites do período, fuso e tratamento de pedidos em preparo documentados e testados. `test_report_period_limits_are_inclusive`, `test_report_period_timezones`, `test_report_includes_due_preparation`.

Evidência: `test_sales_report_period_and_cancellations`, `test_report_period_timezones` e `test_report_invalid_input`, em `tests/integration/test_report_api.py`, e `tests/unit/test_report.py` (PR #77).

### [#18](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/18) — Padronizar validação e erros da API
- [x] Envelope `erro`/`mensagem` e mapeamento do [ADR 0003](adr/0003-modelo-de-erros.md); validação do FastAPI convertida de 422 para 400.
- [x] Dinheiro conforme [ADR 0005](adr/0005-representacao-monetaria.md) (centavos internos, entrada) e [ADR 0007](adr/0007-saida-monetaria.md) (saída com duas casas em rotas comuns, teste de corpo bruto).
- [x] Adendo de 29/11 ao ADR 0003: 405 `METODO_NAO_PERMITIDO`; 500 `ERRO_INTERNO` sem detalhes internos no corpo e com log; `detalhes` como `{campo, motivo}` com motivos de lista fechada.
- [x] Contrato de erro consistente, com casos 400, 401, 402, 404, 409, 422 e 503 documentados (401 entra com as exceções da #12).
- [x] Validação de açúcar, identificadores e dinheiro cobre entradas inválidas sem mutação (rotas de teste; cada rota do PDF repete o teste na sua issue).

Evidência: PR #32, run [46300398169](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46300398169); `tests/integration/test_error_contract.py`, `test_money_api.py`, `test_openapi_errors.py`, `tests/unit/test_domain_errors.py`, `test_error_mapping.py`, `test_money.py`.

### [#19](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/19) — Validar persistência e recuperação
- [x] Reabrir banco conserva estoque, crédito, estado e pedidos. `test_restart_recovery`, `test_restart_preserves_state_through_the_app`.
- [x] Falha transacional e reinicialização durante preparo não duplicam consumo ou conclusão. `test_failed_order_then_restart_leaves_nothing`, `test_restart_during_preparation_keeps_order_preparing`, `test_restart_after_deadline_concludes_once`, `test_cancel_after_restart_refunds_once`.

Evidência: `test_restart_recovery` e os demais testes de `tests/integration/test_restart_recovery.py` (PR #79).

### [#20](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/20) — Consolidar testes de caixa-preta e relatório de qualidade
- [x] Partições, limites e transições rastreados para RN01–RN12. [docs/testes/caixa-preta.md](testes/caixa-preta.md), com 84 testes citados; `test_black_box_document_cites_existing_tests`.
- [x] Cobertura >=75% medida, relatório de 1–2 páginas com métricas e análise estática. 100% de linhas e de ramos na CI de `main`; [relatório de qualidade](quality-report.md) final de 14/12/2026.

Evidência: suíte completa na CI de `main` ([run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676)); documento de caixa-preta no PR #81.

### [#21](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/21) — Documentar API, arquitetura e padrões
- [x] OpenAPI declara as respostas de erro do ADR 0003 por rota, o formato monetário do ADR 0005 e os parâmetros `from`/`to`. `test_openapi_error_contract`, `test_openapi_numbers_are_money`, `test_openapi_documents_report`.
- [ ] OpenAPI gerado exportado em `docs/api/openapi.yaml`, substituindo o contrato parcial de 26/11; test_openapi_contract confirma que as descrições de D-Q3 e D-Q6 e os exemplos de `from`/`to` estão presentes. Feito de outra forma: o arquivo continua escrito à mão, agora com as 14 rotas, e `test_openapi_contract` e `test_generated_openapi_has_no_undocumented_route` conferem rotas, métodos e códigos de resposta com o OpenAPI gerado. O teste não confere descrições nem exemplos; a conferência manual de 14/12/2026 está no cabeçalho do arquivo.
- [x] OpenAPI e fluxo completo reproduzíveis; README atualizado. `test_postman_collection_runs_end_to_end`; README, seção "Endpoints".
- [ ] ~~Documento justifica padrão ou solução simples; diagrama de até uma página fiel ao código.~~ Movido para [#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34) em 30/11.

Evidência: `test_openapi_contract`, `test_generated_openapi_has_no_undocumented_route` e `test_postman_collection_runs_end_to_end` (PR #80).

### [#22](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/22) — Preparar checkpoint de 18/11
Fechada em 26/11/2026. Checkpoint realizado em 18/11; registro em [checkpoint-18-11.md](checkpoint-18-11.md).
- [ ] Demonstração de cardápio → crédito → pedido → conclusão → troco. Não atendido: não havia código em 18/11. O fluxo foi implementado depois (M2) e entra no vídeo (#35).
- [ ] Estado do backlog, riscos, cobertura atual e limitações apresentados ao docente. Não verificável: o repositório guarda o material que existia em 18/11, mas não o que foi apresentado.

Evidência: [checkpoint-18-11.md](checkpoint-18-11.md).

### [#23](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/23) — Reunir contribuições, declarações e vídeo
- [ ] Histórico real dos cinco integrantes e declarações individuais sem autoria fictícia. Responsabilidade da equipe (E05) e de cada integrante (E06); acompanhamento na #23, que continua aberta.
- [ ] ~~Vídeo sugerido de 10–15 min demonstra código, testes e fluxo; links acessíveis.~~ Movido para [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) em 30/11.

Evidência: [checklist de entrega](entrega/checklist.md), linhas E05 e E06.

### [#24](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/24) — Auditar e entregar os sete artefatos
- [ ] Execução em ambiente limpo e revisão dos sete artefatos. Não registrada no repositório até 14/12/2026 ([checklist](entrega/checklist.md)).
- [ ] Entrega até 09/12/2026; release/tag após revisão, com pendências declaradas. Pendências declaradas no README; não há release nem tag de versão no GitHub.

Evidência: ensaio final em ambiente limpo, a registrar no [checklist](entrega/checklist.md).

### [#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27) — Aplicar proteção da branch main
- [x] Ruleset de `.github/ruleset-main.json` aplicado pelo administrador em 29/11 e verificado pelo agente; proteção clássica removida (fonte única).
- [x] Check `testes-e-analise` exigido (verificação de 29/11, 13:31). O responsável fez a própria verificação e fechou a #27 em 29/11, às 15:37.

Evidência: verificação de 29/11, 13:31, em [configuracao-github.md](configuracao-github.md) e na #27.

### [#34](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/34) — Documento de projeto e diagrama (E04)
- [x] Para cada situação de projeto: problema, padrão considerado, benefícios, custos e decisão (Repository e unidade de trabalho; controle de estados; Strategy e Factory). [Documento de projeto](documento-de-projeto.md), seção 2.
- [ ] Diagrama de até uma página conferido contra o código de `main` no último commit antes de 09/12. Conferido contra o código final em 14/12/2026 (seção 4 do documento); falta confirmar no PDF da entrega que cabe em uma página.

Evidência: `docs/documento-de-projeto.md` (PR #82, conferência final de 14/12/2026).

### [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) — Vídeo de demonstração (E07)
- [x] Roteiro versionado cobre código, testes com cobertura e o fluxo do PDF pelo Swagger, incluindo operador. `docs/video/roteiro.md` (PRs #56, #69 e #71).
- [ ] Vídeo de 10–15 min gravado sobre commit de `main` com CI verde; link acessível no README. Sem link no repositório em 14/12/2026.

Evidência: `docs/video/roteiro.md`; o link do vídeo ainda não existe.

### [#36](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/36) — Testar pedidos concorrentes com conexões independentes
- [x] Dois pedidos simultâneos em conexões independentes: exatamente um aceito; crédito e estoque debitados uma vez. `test_order_atomicity_and_concurrency`.
- [x] 20 repetições sem falha intermitente, sincronizadas por `threading.Barrier`, sem `sleep`. `REPETICOES = 20` e `threading.Barrier(2)` em `tests/integration/test_order_concurrency.py`.

Evidência: `test_order_atomicity_and_concurrency` (PR #78).

## Definition of Done
- Requisito e issue identificados; critérios de aceite demonstrados. Funcionalidades e refatorações têm spec em `.kiro/specs/<issue>-<resumo>/`.
- Código nas camadas corretas: controllers sem regra de negócio; regras em serviços/domínio; SQL apenas na persistência.
- Testes unitários e de integração pertinentes, incluindo limites e erros; cobertura global da aplicação >=75%. Não excluir módulos para atingir artificialmente a meta.
- CI executa testes, cobertura, lint e verificação de formatação; métricas de complexidade registradas; nenhum problema crítico novo. Aplicável a PRs de código após #3.
- Mudanças monetárias/estoque com atomicidade, persistência e concorrência verificadas quando relevantes.
- Outro integrante revisa o PR; comentários relevantes resolvidos.
- OpenAPI/Postman atualizados quando a API muda, com exemplos e códigos de erro.
- README, [CONTEXT](CONTEXT.md), [CHANGELOG](../CHANGELOG.md), ADR (se aplicável), diagrama, [matriz](rastreabilidade.md), [relatório de qualidade](quality-report.md) e [contribuições](contributions.md) atualizados quando afetados.
- Evidências reais e autoria preservadas; nenhum segredo ou banco local versionado.
- PR somente documental: links, consistência e revisão por outro integrante; a CI completa roda mesmo assim e precisa ficar verde. Não declarar cobertura fictícia.

## Branches, commits e PRs
Decisão do responsável em 25/11/2026 (decisão 2): `develop` foi abandonada.

- `main` é a única branch de longa duração e contém a versão revisada.
- Branches de trabalho partem de `main` e levam um resumo do título da issue, sem número (30/11/2026): `feature/<resumo>`, `fix/<resumo>`, `docs/<resumo>`, `test/<resumo>`. Nomes por issue em [kickoff](kickoff.md). Branches criadas antes dessa data mantêm o nome antigo (`feature/<issue>-<resumo>`).
- Todo PR mira `main`, segue o [template](../.github/PULL_REQUEST_TEMPLATE.md) e precisa de aprovação de outro integrante.
- Proteção de `main`: PR obrigatório com 1 aprovação, aprovações descartadas após novo push, conversas resolvidas, regras valendo também para administradores, sem force push e sem exclusão. **Aplicada em 29/11/2026** pelo administrador, com o ruleset de `.github/ruleset-main.json` como fonte única e sem bypass ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27), [configuração do GitHub](configuracao-github.md)). A proteção clássica de `.github/branch-protection-main.json` foi removida; o arquivo ficou obsoleto.
- CI verde obrigatória: o ruleset exige o check `testes-e-analise` (job da #3) desde 29/11/2026, com a branch atualizada em relação a `main`.
- `develop` estava atrás de `main` (seu único commit, ce5eca4, já está em `main`). Foi arquivada como a tag `archive/develop` e a branch remota foi removida. Para consultar: `git checkout archive/develop`.

Usar Conventional Commits em inglês (decisão de 27/11/2026; commits anteriores em português): feat, fix, docs, test, refactor, chore, ci. Exemplo: feat(credito): validate accepted denominations; rodapé Refs #7. Commits pequenos e coesos, sem atribuir ao grupo trabalho não realizado por ele.

PR descreve problema, mudança, requisitos, testes executados e riscos. Preferir uma issue por PR.

## Testes e rastreabilidade
[Matriz requisito → issue → teste](rastreabilidade.md). Usar partição de equivalência, valores-limite e transições de estado. Ex.: crédito 49,50 + 0,50 aceito versus 50 + 0,50 rejeitado; alerta exatamente no limite não aciona; açúcar -1/0/3/4; conclusões 29/30; reposição no limite e acima. Testar falha de transação, cancelamento repetido, corrida pedido/troco e reinício. Relógio controlado evita sleeps. Esses testes existem: 674 na última CI de `main`, com os nomes na [matriz](rastreabilidade.md) e nos [critérios de caixa-preta](testes/caixa-preta.md).

## Riscos e mitigação
| Risco | Mitigação |
|---|---|
| Prazo e aprendizado da stack | Fluxo vertical primeiro; ambiente reproduzível; revisão do plano no checkpoint |
| Débito duplicado / estoque negativo | Transações, serialização e testes concorrentes reais |
| Divergência de estado após reinício | Persistir término previsto e testar recuperação idempotente |
| Requisitos ambíguos | Resolver questões de requisitos.md na issue antes da implementação; decisões de 25 e 26/11 registradas em requisitos.md e ADRs 0003–0005 |
| Hooks do Kiro não verificados como ativos | Executar testes e análise estática à mão (README) até a verificação; CI da #3 é a garantia que vale |
| Proteção de `main` exige revisão de outro integrante | Revisores definidos por issue; PRs pequenos para revisão rápida |
| SQLite e concorrência | Configurar transações explicitamente, testar conexões independentes; reavaliar PostgreSQL se necessário |
| Cobertura apenas numérica | Caixa-preta, limites e transições; revisar qualidade das asserções |
| Participação concentrada | Distribuir issues e revisões; preservar histórico e declarações individuais |
| Vídeo/documentação tardios | Atualizar desde 03/11; ensaiar fluxo em ambiente limpo antes de 08/12 |
| Administração GitHub indisponível pelo conector | Aplicar script idempotente com GitHub CLI autenticado e conferir resultados |

Situação em 14/12/2026: os riscos técnicos têm teste na CI (débito duplicado: `test_order_atomicity_and_concurrency` e `test_change_concurrent_requests_return_credit_once`; reinício: `tests/integration/test_restart_recovery.py`; cobertura apenas numérica: [critérios de caixa-preta](testes/caixa-preta.md)). A ativação dos hooks do Kiro não foi verificada ([CONTEXT](CONTEXT.md#bloqueios)). O vídeo e o ensaio em ambiente limpo ainda não foram feitos.

## Evidências das sete entregas
| Entrega | Evidência final prevista | Issue | Situação em 14/12/2026 |
|---|---|---|---|
| E01 | README, instruções reproduzíveis e histórico do repositório | #1, #24 | README final; ensaio em pasta limpa não registrado |
| E02 | API executável, OpenAPI e fluxo completo | #2, #21 | Pronta: 14 rotas, Swagger, `docs/api/openapi.yaml` e coleção Postman, conferidos na CI |
| E03 | Relatório de 1–2 páginas, cobertura e métricas de análise | #20 | Pronto: [relatório de qualidade](quality-report.md) final |
| E04 | Documento de projeto com decisão de padrão e diagrama de até uma página | #34 (de #21 desde 30/11) | Pronto: [documento de projeto](documento-de-projeto.md) conferido com o código; falta conferir o tamanho do diagrama no PDF |
| E05 | Histórico real de commits, PRs e revisões dos integrantes | #23 | Histórico no GitHub; registro em `docs/contributions.md` com a equipe |
| E06 | Declarações individuais curtas e verificáveis | #23 | Responsabilidade de cada integrante |
| E07 | Vídeo de demonstração; 10–15 minutos sugeridos | #35 (de #23 desde 30/11) | Roteiro pronto; sem vídeo publicado |

## Próximas ações
Registro histórico de 26/11/2026, substituído pela [situação final](#situação-final); o que falta para a entrega está no [README](../README.md#pendências-da-entrega).

Atualizado em 26/11/2026 (segunda rodada de decisões). Revisar as specs de #2 e #3 e autorizar a implementação. Aplicar a proteção de `main` (#27, passo a). Obter revisão de outro integrante e mesclar o PR #26 (#1). Executar `scripts/configure-github.ps1 -Apply` e registrar o resultado. Preencher o registro do checkpoint (#22). Distribuir responsáveis pelas issues de M2. Quando o workflow da #3 passar, exigir o check na proteção de `main` (#27, passo b).
