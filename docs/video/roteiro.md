# Roteiro do vídeo de demonstração (E07)

Issue: [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) "Vídeo de demonstração (E07)". O PDF pede um vídeo de 10 a 15 minutos "mostrando o código, a execução dos testes e as chamadas". Este roteiro divide **14 min 30 s** entre os cinco integrantes, para o vídeo mostrar a participação de cada um.

Status: **roteiro dividido** (04/12/2026). Grave só quando toda a fila da issue #53 estiver em `main` com a CI verde. As respostas esperadas abaixo vêm de um ensaio de 04/12 com o código completo (674 testes). Horários e datas (`previsaoTermino`, `expiraEm`) mudam no dia da gravação.

## Divisão
| Bloco | Tempo | Duração | Quem | Conteúdo | Requisito |
|---|---|---|---|---|---|
| 1 | 0:00–1:30 | 1:30 | Rômulo | Abertura: problema, equipe, stack | E01 |
| 2 | 1:30–3:00 | 1:30 | Pedro | Arquitetura: camadas, Repository, Unidade de Trabalho, tabela de estados | PDF seção 3, E04 |
| 3 | 3:00–4:30 | 1:30 | Bruno | Uma regra de negócio e o teste que a prova (`aceitar_pedido`) | RN02, RN03, RN04 |
| 4 | 4:30–6:00 | 1:30 | Rodrigo | Testes e cobertura (674, 100%), Ruff, Radon, relatório de qualidade | E03 |
| 5 | 6:00–9:30 | 3:30 | Thales | Fluxo do cliente no Swagger e em `/demo/` | RN01–RN06, RN10 |
| 6 | 9:30–11:30 | 2:00 | Pedro | Fluxo do operador | RN07–RN12, EST01 |
| 7 | 11:30–13:00 | 1:30 | Rodrigo | Persistência no reinício, CI, E01 e E02 | ENG-PERSIST, E01, E02 |
| 8 | 13:00–14:30 | 1:30 | Rômulo | Uso de agentes de IA, rastreabilidade, encerramento | E05, E06 |

Tempo por pessoa: Rômulo 3:00, Pedro 3:30, Bruno 1:30, Rodrigo 3:00, Thales 3:30.

## Antes de gravar (todos)
**Como gravar.** Os blocos 5, 6 e 7 usam a mesma API e o mesmo banco, nessa ordem: o operador vê o estoque que o cliente gastou, e o reinício mostra o que os dois gravaram. Gravem os três numa só chamada (Meet, Zoom ou Teams, com gravação), com a tela de quem roda a API (sugestão: Thales). Pedro e Rodrigo pedem o controle remoto da tela nos blocos deles, ou narram enquanto Thales executa. Os blocos 1 a 4 e 8 podem ser gravados separados, cada um na própria máquina, e juntados na edição.

**Abertura de cada bloco.** Cada pessoa começa com uma frase: "Sou <nome>. Neste bloco mostro <assunto>." Se quiser, cite os PRs que revisou (são os mesmos da sua declaração, E06). A câmera ligada no começo do bloco ajuda a mostrar quem fala.

**Máquina da demonstração (blocos 5 a 7):**
1. Escolha o commit: o último de `main` com a CI verde. Anote o hash curto e o link do run; os dois vão na descrição do vídeo.
2. Em uma pasta limpa: `git clone`, ambiente virtual e `python -m pip install -e ".[dev]"` (README, "Executar localmente").
3. Variáveis de ambiente, no mesmo terminal em que a API vai subir:
   ```bash
   export OPERADOR_USUARIO=operador
   export OPERADOR_SENHA=senha-do-video
   export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
   export MAQUINA_CAFE_DATABASE_URL=sqlite:///video.db
   ```
   ```powershell
   $env:OPERADOR_USUARIO = "operador"
   $env:OPERADOR_SENHA = "senha-do-video"
   $env:JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(32))"
   $env:MAQUINA_CAFE_DATABASE_URL = "sqlite:///video.db"
   ```
   Apague `video.db` antes de cada tentativa, para começar com os reservatórios cheios e sem pedidos.
4. Abra antes: o editor com `src/maquina_cafe/`, dois terminais na raiz, o navegador com **duas abas** do Swagger em <http://127.0.0.1:8000/docs> e uma aba em <http://127.0.0.1:8000/demo/>.
5. Feche notificações e aumente a fonte do terminal, do editor e do navegador.

---

## Bloco 1 — 0:00–1:30 — Rômulo — Abertura
**Na tela:** `README.md`, seções "Escopo", "Equipe" e "Stack e arquitetura"; depois a tabela "Divisão" deste roteiro.

**Dizer:**
- O problema do PDF: uma máquina de café automática com cinco bebidas, seis reservatórios, crédito em moedas e notas, pedidos com açúcar, quatro estados (PRONTA, PREPARANDO, AGUARDANDO_LIMPEZA, MANUTENCAO), um operador e relatórios. São doze regras de negócio, RN01 a RN12.
- A API REST faz o papel do painel da máquina: cliente e operador chamam as rotas pelo Swagger, pelo Postman ou pela página `/demo/`.
- A equipe: Bruno, Pedro, Rodrigo, Rômulo e Thales, e como o vídeo está dividido.
- A stack: Python 3.12, FastAPI, SQLite com SQLAlchemy e Alembic (migrações), pytest, Ruff, Radon e GitHub Actions.
- O commit e o run da CI que aparecem no vídeo (hash na descrição).

## Bloco 2 — 1:30–3:00 — Pedro — Arquitetura
**Na tela, nesta ordem:**
1. `docs/arquitetura.md` (diagrama das camadas).
2. As pastas `src/maquina_cafe/api/`, `services/`, `domain/` e `persistence/`.
3. `src/maquina_cafe/domain/state.py`, a constante `TRANSICOES`.
4. `src/maquina_cafe/services/unit_of_work.py` (as interfaces) e `src/maquina_cafe/persistence/unit_of_work.py` (`SqlAlchemyUnitOfWork`).
5. `tests/unit/test_architecture.py`.

**Comando:**
```bash
python -m pytest -q tests/unit/test_architecture.py tests/unit/test_state.py
```
Esperado: `111 passed`.

**Dizer:**
- Cada camada tem um papel. A rota só converte JSON. A regra fica no domínio. O serviço abre a transação. Só a persistência conhece SQL.
- `test_architecture.py` lê os imports de cada arquivo e falha se, por exemplo, o domínio importar FastAPI ou SQLAlchemy.
- Repository e Unidade de Trabalho (ADR 0002): cada operação abre uma unidade de trabalho e grava tudo ou nada. O SQLite abre a transação com `BEGIN IMMEDIATE`, então duas escritas ao mesmo tempo não se atropelam.
- Tabela de estados (ADR 0008): sete transições permitidas, de quatro estados e seis eventos. Qualquer outra combinação dá 409 `ESTADO_INVALIDO`. `test_state.py` testa os 24 pares.

## Bloco 3 — 3:00–4:30 — Bruno — Uma regra de negócio e o teste
**Na tela, nesta ordem:**
1. `src/maquina_cafe/domain/order.py`, a função `aceitar_pedido`.
2. `tests/unit/test_order.py`: `test_accept_order_pdf_example` e `test_accept_order_check_order`.
3. `src/maquina_cafe/services/orders.py`, `PedidoService.criar`.

**Comandos:**
```bash
python -m pytest -v tests/unit/test_order.py -k "pdf_example or check_order"
python -m pytest -v tests/integration/test_orders_api.py -k rollback
```
Esperado: os dois testes de `test_order.py` e `test_order_rollback_on_midway_failure` com `PASSED`.

**Dizer:**
- `aceitar_pedido` verifica nesta ordem: estado da máquina, depois crédito, depois estoque. A primeira regra violada vira o erro (ADR 0003).
- O exemplo do PDF virou teste: com R$ 10,00, um cappuccino com 2 açúcares deixa R$ 3,50 de crédito e desconta 40 ml de água, 8 g de café, 100 ml de leite, 5 g de chocolate, 10 g de açúcar e 1 copo.
- `test_accept_order_check_order` monta uma máquina sem crédito e sem copo ao mesmo tempo e confere que o erro é o de crédito.
- RN03: `PedidoService.criar` grava crédito, estoque, estado e o pedido na mesma unidade de trabalho. O teste de reversão simula uma falha no meio da gravação e confere que nada mudou.

## Bloco 4 — 4:30–6:00 — Rodrigo — Testes e qualidade
**Na tela:** o terminal; depois `docs/quality-report.md` e `docs/testes/caixa-preta.md`.

**Comandos, nesta ordem:**
```bash
python -m pytest --cov=src/maquina_cafe --cov-branch --cov-report=term-missing:skip-covered --cov-fail-under=75 -q
ruff check .
ruff format --check .
python scripts/ci/radon_gate.py src
```
Esperado:
- pytest: `674 passed` e a linha `TOTAL 1437 0 168 0 100%`;
- `ruff check .`: `All checks passed!`;
- `ruff format --check .`: `210 files already formatted`;
- Radon: `Radon: 0 falha(s), 0 aviso(s) de classe C.`

**Dizer:**
- 674 testes: 397 unitários e 277 de integração. Cobertura de 100% das linhas e de 100% dos ramos; a CI exige pelo menos 75%.
- Os testes seguem critérios de caixa-preta por regra (partições de equivalência, valores-limite e transições de estado), listados em `docs/testes/caixa-preta.md`. Um teste falha se esse documento citar um teste que não existe.
- Ruff faz o lint e a formatação. O Radon mede a complexidade ciclomática e o índice de manutenibilidade, com limites que quebram a CI.
- O relatório de qualidade (E03) junta essas medições, os problemas encontrados e as correções.

## Bloco 5 — 6:00–9:30 — Thales — Fluxo do cliente
**Na tela:** o terminal da API, as duas abas do Swagger e, no fim, `/demo/`.

**Passos e respostas esperadas:**
1. Terminal: `uvicorn maquina_cafe.api.app:create_app --factory`. Esperado: `Application startup complete.` Dizer: na primeira subida a API cria o banco, aplica as migrações e enche os reservatórios.
2. `GET /produtos` → as cinco bebidas; cappuccino `"preco": 6.50`, `"tempoPreparoSegundos": 12`, todas `"disponivel": true`.
3. `POST /credito` `{"valor": 3.00}` → 400 `DADOS_INVALIDOS`, "Valor não aceito. Valores aceitos: R$ 0,50, R$ 1,00, R$ 2,00, R$ 5,00, R$ 10,00 e R$ 20,00." (RN01).
4. `POST /credito` `{"valor": 10.00}` → 200 `{"credito": 10.00}`.
5. `POST /pedidos` `{"produtoId": 4, "acucar": 2}` → 201 com `"id": 1`, `"status": "EM_PREPARO"`, `"preco": 6.50`, `"creditoRestante": 3.50` e `previsaoTermino` 12 s depois, com `-03:00`.
6. Logo em seguida, `POST /pedidos` `{"produtoId": 1, "acucar": 0}` → 409 `MAQUINA_OCUPADA`, "A máquina está preparando outra bebida." (RN04).
7. `GET /pedidos/1` → `"status": "EM_PREPARO"`. Depois de 12 s, de novo → `"status": "CONCLUIDO"`. `GET /status` → `{"estado": "PRONTA", "credito": 3.50}`.
8. `POST /pedidos` `{"produtoId": 5, "acucar": 0}` → 402 `CREDITO_INSUFICIENTE`, "Crédito de R$ 3,50 não cobre o preço de R$ 7,00." (RN02).
9. `POST /troco` → `{"valorDevolvido": 3.50, "credito": 0.00}` (RN06).
10. Cancelamento (RN05). **Antes**, deixe na segunda aba do Swagger `POST /pedidos/{id}/cancelar` com `id` 2, pronto para enviar, porque o preparo dura 12 s.
    - `POST /credito` `{"valor": 5.00}` e `{"valor": 2.00}` → `{"credito": 7.00}`;
    - `POST /pedidos` `{"produtoId": 5, "acucar": 0}` → 201, `"id": 2`, `"creditoRestante": 0.00`;
    - na segunda aba, antes de 12 s: `POST /pedidos/2/cancelar` → `{"id": 2, "status": "CANCELADO", "valorDevolvido": 7.00, "credito": 7.00}`;
    - `POST /troco` → `{"valorDevolvido": 7.00, "credito": 0.00}`.
11. Aba `/demo/` por uns 20 s: o mesmo cardápio, estado PRONTA e crédito R$ 0,00.

**Dizer:**
- Os números são os do exemplo do PDF: R$ 10,00, cappuccino com 2 açúcares, sobra R$ 3,50.
- Todo erro tem o mesmo formato `{"erro", "mensagem"}` e o código HTTP do contrato (ADR 0003).
- O preparo não tem relógio em segundo plano. A próxima requisição depois do prazo conclui o pedido, na mesma transação.
- No cancelamento o preço volta ao crédito, mas os ingredientes não voltam ao estoque (decisão D-Q8). O operador vai ver isso no próximo bloco.
- A página `/demo/` é só outro cliente da mesma API: ela não tem regra nenhuma.

## Bloco 6 — 9:30–11:30 — Pedro — Fluxo do operador
**Na tela:** a mesma aba do Swagger; o segundo terminal no passo 4.

**Passos e respostas esperadas:**
1. `GET /operador/estoque` sem token → 401 `NAO_AUTORIZADO`, "Token ausente ou inválido." (exemplo 8 do PDF).
2. `POST /operador/login` `{"usuario": "operador", "senha": "senha-do-video"}` → 200 com `token`, `"tipo": "Bearer"` e `expiraEm`. Botão "Authorize", cole o token.
3. `GET /operador/estoque` → água 1910, café 492, leite 780, chocolate 365, açúcar 290, copos 48, todos `"nivelBaixo": false`. Os ingredientes do chocolate cancelado não voltaram.
4. Simular falta de copos. No segundo terminal (o mesmo comando serve no bash e no PowerShell):
   ```bash
   python -c "import sqlite3; c = sqlite3.connect('video.db'); c.execute('UPDATE reservatorio SET quantidade = ? WHERE item = ?', (9, 'copos')); c.commit()"
   ```
   `GET /operador/estoque` → copos `"atual": 9`, `"nivelBaixo": true` (RN11: alerta estritamente abaixo de 10 copos).
5. `POST /operador/estoque/reabastecer` `{"item": "copos", "quantidade": 41}` → 409 `ESTADO_INVALIDO`: reabastecer só em manutenção.
6. `POST /operador/manutencao` `{"acao": "ENTRAR"}` → `{"estado": "MANUTENCAO"}` (RN08). Opcional: `POST /credito` agora dá 503 `MAQUINA_EM_MANUTENCAO`.
7. `POST /operador/estoque/reabastecer` `{"item": "copos", "quantidade": 41}` → `"atual": 50`. De novo com `"quantidade": 1` → 422 `CAPACIDADE_EXCEDIDA`, "A reposição ultrapassa a capacidade do reservatório: copos 50 + 1 > 50 unidades." (RN09).
8. `POST /operador/limpeza` → `{"estado": "MANUTENCAO", "preparosDesdeLimpeza": 0}` (RN07).
9. `POST /operador/manutencao` `{"acao": "SAIR"}` → `{"estado": "PRONTA"}`.
10. `PUT /operador/produtos/{id}/preco`, `id` 4, `{"preco": 6.75}` → cappuccino `"preco": 6.75`. `GET /produtos` já mostra o preço novo (RN10).
11. `GET /operador/relatorio` com `from` e `to` do dia da gravação, por exemplo `2026-12-09T00:00:00` e `2026-12-09T23:59:59` → `"quantidadeTotal": 1`, `"faturamentoTotal": 6.50`, uma linha do cappuccino (RN12).

**Dizer:**
- O token é um JWT assinado com o segredo do ambiente e vale uma hora; sem ele, toda rota do operador dá 401.
- Na RN07, depois de 30 preparos sem limpeza a máquina fica em AGUARDANDO_LIMPEZA. Fazer 30 pedidos não cabe no vídeo; o teste `test_cleaning_cycle` prova o ciclo.
- O reabastecimento que passaria da capacidade é recusado inteiro, não "até encher".
- O relatório soma o preço cobrado (R$ 6,50, não o novo) e ignora o pedido cancelado.

## Bloco 7 — 11:30–13:00 — Rodrigo — Persistência, CI, E01 e E02
**Passos e respostas esperadas:**
1. Swagger: `POST /credito` `{"valor": 2.00}` → `{"credito": 2.00}`.
2. Terminal da API: Ctrl+C, depois o mesmo `uvicorn maquina_cafe.api.app:create_app --factory`.
3. Swagger, sem fazer login de novo:
   - `GET /status` → `{"estado": "PRONTA", "credito": 2.00}`;
   - `GET /operador/estoque` → copos 50, o resto igual ao bloco 6 (o token continua válido, porque o segredo é o mesmo);
   - `GET /pedidos/1` → `"status": "CONCLUIDO"`;
   - `GET /produtos` → cappuccino 6.75.
4. GitHub: aba Actions, o run verde do commit gravado. Abra o job `testes-e-analise` e mostre as etapas: Ruff (lint), Ruff (formatação), Testes e cobertura, Radon, Pacote (wheel), Fumaça (uvicorn). No fim da página, o artefato `relatorios-qualidade`.
5. `README.md`, seções "Executar localmente", "Testes" e "Análise estática"; `docs/api/openapi.yaml`; `docs/api/postman/maquina-cafe.postman_collection.json`.

**Dizer:**
- Crédito, estado, estoque, preços e pedidos ficam no SQLite e sobrevivem ao reinício. Os testes de `tests/integration/test_restart_recovery.py` cobrem também o reinício no meio de um preparo.
- A CI roda em todo PR e em todo push em `main`. A regra de `main` exige o check `testes-e-analise` verde e a aprovação de um integrante. O projeto não tem implantação automática: a entrega é o repositório.
- E01: o README tem os comandos de instalação, execução, testes e análise, para Linux e Windows.
- E02: a API documentada no Swagger (`/docs`), no contrato `openapi.yaml` e na coleção Postman com 23 requisições. Dois testes conferem que o contrato e a coleção batem com a API.

## Bloco 8 — 13:00–14:30 — Rômulo — Agentes de IA, rastreabilidade e encerramento
**Na tela, nesta ordem:**
1. `docs/contributions.md`, seções "Uso de agente de IA", "Fase de revisão e validação" e "Registro de mudanças".
2. GitHub, lista de PRs fechados: abra um PR e mostre a descrição, a aprovação de um integrante e o check verde.
3. `docs/rastreabilidade.md`.
4. A issue #53.

**Dizer:**
- Dois agentes de IA ajudaram: o Kiro gerou código, testes e documentação em sessões abertas pelo Rômulo (commits com autor "Kiro Agent"); o Claude ajudou em revisões, na documentação e no relatório de qualidade.
- As decisões de produto e de escopo, as revisões e a validação ficaram com o grupo. Nenhum PR entrou em `main` sem a aprovação de um integrante e a CI verde. Cada PR teve até 400 linhas de código, para caber numa revisão.
- A matriz de rastreabilidade liga cada regra à issue, ao código, ao teste e ao PR mesclado. É dela que cada um tira os PRs da própria declaração (E06).
- Limitações conhecidas: a API roda num processo só; o JavaScript da página `/demo/` não entra na cobertura.
- Encerramento: link do repositório e agradecimento.

---

## Plano B durante a gravação
- **Perdeu a janela de 12 s do cancelamento:** o pedido 2 conclui e o crédito fica em 0,00. Insira R$ 5,00 e R$ 2,00 de novo, peça outro chocolate (`id` 3) e cancele o 3. No bloco 6, os números do estoque mudam.
- **O comando do passo 4 do bloco 6 falhou:** pule a simulação e mostre `python -m pytest -v tests/integration/test_stock_api.py -k low_levels`.
- **Algo saiu do roteiro nos blocos 5 a 7:** pare a API, apague `video.db` e recomece do bloco 5.

## Depois de gravar
- Conferir a duração (meta 14:30; o PDF aceita de 10 a 15 minutos), o áudio e se o terminal está legível.
- Publicar num link que abra sem login. Colocar o link, o hash do commit e o run da CI no README (seção "Cronograma e entregas") e no [checklist de entrega](../entrega/checklist.md).
- Cada integrante registra na própria página de `docs/contribuicoes/` o bloco que apresentou; quem gravou e editou anota isso em `docs/contributions.md`.
