# Kickoff da onda 2 — quem começa o quê, agora

> **Registro histórico (30/11/2026).** Este arquivo orientou a execução paralela da onda 2 e não é mais atualizado. Todas as issues e rotas que ele cita estão em `main` desde 09/12/2026; situação final no [CONTEXT](CONTEXT.md#estado-atual) e na [matriz](rastreabilidade.md).

Atualizado em 30/11/2026. Entrega final: **09/12/2026**. Esta folha basta para começar a trabalhar sem ler o plano inteiro. Detalhes, se precisar: [CONTEXT](CONTEXT.md), [plano](plano-de-projeto.md) (quadro por título), [contratos da onda 2](contratos/wave-2.md).

## Como ler a tabela
- **Estratégia**
  - *code now*: dependências já estão em `main`; implemente.
  - *code against contract*: a dependência ainda não está em `main`, mas a interface pública dela está fixada em [docs/contratos/wave-2.md](contratos/wave-2.md). Implemente contra essa assinatura (ver "Código contra contrato" abaixo).
  - *spec now*: escreva a spec (`requirements.md`, `design.md`, `tasks.md`) na mesma branch em que depois vai implementar.
  - *docs now*: entregável de documentação que já pode avançar.
- **Contratos**: identificadores C-xx do arquivo de contratos que você pode supor estáveis.
- Os arquivos de spec e de contratos chegam a `main` pelos PRs #42 (`docs/specs/wave-2`) e #43 (`docs/contratos/wave-2`). Enquanto não forem mesclados, leia-os nessas branches no GitHub; os links desta folha só funcionam depois do merge.
- [P04] e [P12] foram divididas porque cada PR de código tem limite de 400 linhas (src/, tests/, scripts/ e configuração; Markdown fora). As partes abrem em sequência, cada uma a partir de `main` atualizada, depois do merge da anterior.

## Quem pode começar o quê

| Issue (título no GitHub) | Estratégia | Arquivo inicial | Critério de aceite (uma linha) | Branch | Contratos que pode supor |
|---|---|---|---|---|---|
| [P04] Criar banco, migrações e inicialização idempotente (#4) | code now (agente, em três PRs em sequência) | `src/maquina_cafe/persistence/database.py` | Primeira inicialização grava PRONTA, crédito 0 e os seis reservatórios cheios; reiniciar não muda nada | `feature/banco-esquema-inicializacao` (parte 1, PR #41); `feature/banco-migracoes-cli` (parte 2); `feature/banco-unidade-de-trabalho` (parte 3) | publica C-01 e C-02 (parte 1), C-03 (parte 3) |
| [P12] Autenticar e autorizar operador (#12) | code now (agente, em dois PRs em sequência) | `src/maquina_cafe/api/auth.py` | Login com as credenciais do ambiente devolve JWT de 1 h; rota `/operador/*` sem token válido responde 401 `NAO_AUTORIZADO` | `feature/autenticar-operador` (parte 1, PR #40); `feature/autenticar-operador-rotas` (parte 2) | publica C-04, C-05 (parte 1 e 2), C-06 e C-12 (parte 2) |
| [P05] Implementar cardápio e disponibilidade (#5) | code against contract | `src/maquina_cafe/domain/catalog.py` | `GET /produtos` lista as cinco bebidas com preço do banco e `disponivel` calculado só pelo estoque | `feature/cardapio-disponibilidade` | C-01, C-02, C-03, C-04 |
| [P07] Inserir crédito e validar limites (#7) | code against contract | `src/maquina_cafe/domain/credit.py` | `POST /credito` aceita só as seis denominações em PRONTA e recusa inteira a inserção acima de R$ 50,00; `GET /status` mostra estado e crédito | `feature/inserir-credito` | C-01, C-03, C-04, C-05 |
| [P09] Aceitar pedido e debitar atomicamente (#9) | code against contract | `src/maquina_cafe/domain/order.py` | Exemplo do PDF (cappuccino, 2 açúcares, R$ 10,00) devolve 201, debita estoque e crédito numa transação e deixa a máquina PREPARANDO | `feature/aceitar-pedido` | C-01, C-02, C-03, C-04, C-05, C-07, C-08, C-09, C-12 |
| [P10] Concluir preparo e controlar estados (#10) | code against contract (começar quando o PR da [P09] estiver aberto) | `src/maquina_cafe/services/preparation.py` | A partir da previsão de término (relógio falso), `GET /pedidos/{id}` mostra CONCLUIDO e o contador sobe 1 uma única vez | `feature/concluir-preparo` | C-03, C-04, C-05, C-07, C-10, C-11, C-12 |
| [P11] Cancelar pedido sem repor ingredientes (#11) | code against contract (começar quando o PR da [P10] estiver aberto) | `src/maquina_cafe/services/orders.py` (método `cancelar`) | Cancelar em preparo devolve o preço ao crédito sem devolver ingredientes; pedido não cancelável → 409 `PEDIDO_NAO_CANCELAVEL` | `feature/cancelar-pedido` | C-03, C-04, C-05, C-07, C-10, C-11, C-12, C-13 |
| [P13] Entrar e sair da manutenção (#13) | code against contract | `src/maquina_cafe/domain/maintenance.py` | Entra só de PRONTA ou AGUARDANDO_LIMPEZA; sai para PRONTA ou, com 30+ preparos, AGUARDANDO_LIMPEZA; transição inválida → 409 `ESTADO_INVALIDO` | `feature/manutencao` | C-01, C-03, C-04, C-05, C-06, C-07, C-10 |
| Testar pedidos concorrentes com conexões independentes (#36) | code against contract (começar quando o PR da [P09] estiver aberto) | `tests/integration/test_order_concurrency.py` | Dois pedidos simultâneos: exatamente um aceito, crédito e estoque debitados uma vez, 20 repetições sem falha | `test/pedidos-concorrentes` | C-03, C-11 |
| [P08] Devolver troco (#8) | spec now | `.kiro/specs/8-devolver-troco/requirements.md` | `POST /troco` devolve todo o crédito e zera o saldo em qualquer estado | `feature/devolver-troco` | C-03, C-05, C-15 |
| [P06] Consultar estoque e alertas (#6) | spec now | `.kiro/specs/6-consultar-estoque/requirements.md` | `GET /operador/estoque` com token lista os seis reservatórios; `nivelBaixo` só estritamente abaixo do limiar | `feature/consultar-estoque` | C-01, C-03, C-06 |
| [P16] Alterar preço de bebida (#16) | spec now | `.kiro/specs/16-alterar-preco/requirements.md` | `PUT /operador/produtos/{id}/preco` aceita valor > 0 com até duas casas; pedidos anteriores mantêm o preço cobrado | `feature/alterar-preco` | C-06, C-08 |
| [P14] Reabastecer reservatórios (#14) | spec now | `.kiro/specs/14-reabastecer/requirements.md` | Só em MANUTENCAO (senão 409 `ESTADO_INVALIDO`); acima da capacidade → 422 `CAPACIDADE_EXCEDIDA`, sem alteração parcial | `feature/reabastecer` | C-01, C-03, C-06, C-14 |
| [P15] Registrar limpeza obrigatória (#15) | spec now | `.kiro/specs/15-registrar-limpeza/requirements.md` | `POST /operador/limpeza` só em MANUTENCAO zera o contador; a 30ª conclusão leva a AGUARDANDO_LIMPEZA (RN07, #37) | `feature/registrar-limpeza` | C-06, C-10, C-14 |
| [P17] Consultar relatório por período (#17) | spec now | `.kiro/specs/17-relatorio-periodo/requirements.md` | `GET /operador/relatorio?from&to` (inclusivos, sem fuso = UTC−03:00) soma só pedidos CONCLUIDO pelo preço cobrado | `feature/relatorio-periodo` | C-06, C-08, C-11, C-12 |
| [P19] Validar persistência e recuperação (#19) | spec now | `.kiro/specs/19-persistencia-recuperacao/requirements.md` | Reabrir a aplicação no mesmo banco preserva estoque, crédito, estado e pedidos; preparo vencido no desligamento conclui uma vez | `test/persistencia-recuperacao` | C-03, C-11, C-13 |
| Substituir httpx por httpx2 no TestClient (aviso de depreciação do Starlette) (#30) | code now | `pyproject.toml` | CI verde sem `StarletteDeprecationWarning` | `test/httpx2` | — |
| [P21] Documentar API, arquitetura e padrões (#21), escopo E02 | docs now | `docs/api/openapi.yaml` (14 rotas, rascunho no PR #44) e `docs/api/postman/` | Coleção Postman executa o fluxo do PDF de ponta a ponta contra a API local | `docs/openapi-postman` | rotas de C-xx |
| Documento de projeto e diagrama (E04) (#34) | docs now | `docs/documento-de-projeto.md` (rascunho no PR #44) | Cada padrão tem problema, decisão, benefícios e custos; diagrama de uma página confere com o código | `docs/documento-de-projeto` | todos |
| [P20] Consolidar testes de caixa-preta e relatório de qualidade (#20) | docs now | `docs/testes/caixa-preta.md` | Cada RN01–RN12 tem partições, limites e transições listadas e ligadas a nomes de teste | `test/caixa-preta-relatorio` | — |
| [P23] Reunir contribuições, declarações e vídeo (#23), escopo E05/E06 | docs now (cada integrante) | `docs/contribuicoes/<sua-conta>.md` (modelo no PR #44) | Cada integrante descreve o que fez, com links para PRs e revisões | `docs/declaracao-<sua-conta>` | — |
| Vídeo de demonstração (E07) (#35) | docs now | `docs/video/roteiro.md` | Roteiro de 10–15 min cobre código, testes e o fluxo do PDF pelo Swagger | `docs/video-demonstracao` | — |
| [P24] Auditar e entregar os sete artefatos (#24) | docs now | `docs/entrega/checklist.md` | Checklist dos sete artefatos com responsável e evidência de cada um | `docs/checklist-entrega` | — |

Fora desta tabela: Interface web de demonstração (#33), extra em M5 e bloqueada até o fluxo do cliente.

Specs prontas para aprovação (onda 2, PR #42): [P05], [P07], [P09], [P10], [P11], [P13] em `.kiro/specs/<número>-<resumo>/`, índice em `docs/specs/wave-2/README.md`, ADR 0008 proposto. A spec da [P04] e a da [P18] já estão em `main`; a da [P12] chega pelo PR #40.

## Código contra contrato
1. Crie a branch a partir de `main` atualizada.
2. Se a issue dona do contrato ainda não foi mesclada, traga a branch dela para a sua (`git merge origin/<branch-da-dona>`). Se a dona ainda não tem branch, crie no seu código **só** o que o contrato declara, com as mesmas assinaturas, num commit separado chamado `chore: stub <contrato> until <issue> merges`.
3. Abra o PR como rascunho. Quando a dona for mesclada, atualize com `main`, apague o stub e rode os testes.
4. Se a assinatura de que você precisa não estiver no contrato, **não invente**: comente na issue dona e no PR dos contratos.

## Branches e PRs
Uma issue por branch, criada a partir de `main` atualizada, com o nome da tabela (`feature/`, `fix/`, `test/` ou `docs/` seguido de um resumo do título, sem número). Commits pequenos no padrão Conventional Commits, em inglês, com `Refs #n` no rodapé. PR para `main` com o [template](../.github/PULL_REQUEST_TEMPLATE.md), `Closes #n` só quando o PR concluir a issue, e a spec da issue no mesmo PR. O PR só é mesclado com a CI `testes-e-analise` verde e **uma aprovação de outro integrante**: o ruleset de `main` bloqueia o resto, inclusive para administradores. Não suba diretamente em `main`.

## Como usar o Kiro
Abra a sua própria sessão do Kiro com a pasta do repositório como raiz. No início, peça para ler `docs/CONTEXT.md`, `docs/kickoff.md` e a spec da sua issue (e o trecho de `docs/contratos/wave-2.md` que ela cita). Peça só a sua issue: não peça ao Kiro para implementar issues de outras pessoas nem para "adiantar" dependências. Siga o steering (`.kiro/steering/project.md`): camadas, nomes, documentação no mesmo PR. Os hooks do Kiro ainda não estão funcionando (CONTEXT, Bloqueios): rode `ruff check .`, `ruff format --check .` e o comando de testes da seção "Testes" do README antes de pedir revisão (a partir do PR #41 a cobertura é medida por pasta, `--cov=src/maquina_cafe`).

## Rotina diária
Cada integrante revisa pelo menos um PR de outra pessoa por dia, em rodízio: Bruno → Pedro → Rodrigo → Rômulo → Thales → Bruno. Antes de pedir revisão e de novo antes do merge, traga `main` para a sua branch (`git merge origin/main`): o ruleset exige a branch atualizada, e um push novo descarta a aprovação anterior, então combine com o revisor de aprovar logo depois da atualização. Mescle no mesmo dia em que o PR é aprovado; PR aprovado parado vira conflito. Bloqueado por outra pessoa? Avise no PR com `@conta` e pegue outra linha da tabela.
