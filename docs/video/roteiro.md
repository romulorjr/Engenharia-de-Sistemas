# Roteiro do vídeo de demonstração (E07)

Issue: [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) "Vídeo de demonstração (E07)". O PDF pede um vídeo de 10 a 15 minutos "mostrando o código, a execução dos testes e as chamadas". Este roteiro divide **14 min 30 s** entre os cinco integrantes e serve de teleprompter: cada bloco diz o que mostrar na tela e o texto para ler.

Status: **teleprompter** (07/12/2026). Grave só quando toda a fila da issue #53 estiver em `main` com a CI verde: os blocos 5 a 8 usam rotas, documentos e a página `/demo/` que entram nos últimos lotes. Condição atendida em 12/12/2026: a fila terminou com o #88 e a CI de `main` está verde. As respostas esperadas vêm de um ensaio com o código completo (674 testes). Horários e datas nas respostas (`previsaoTermino`, `expiraEm`) mudam no dia da gravação.

## Division
| Bloco | Tempo | Duração | Quem | Conteúdo |
|---|---|---|---|---|
| 1 | 0:00–1:30 | 1:30 | Rômulo | Abertura: problema, equipe, stack |
| 2 | 1:30–3:00 | 1:30 | Pedro | Arquitetura: camadas, Repository, Unidade de Trabalho, tabela de estados |
| 3 | 3:00–4:30 | 1:30 | Bruno | Uma regra de negócio e o teste que a prova |
| 4 | 4:30–6:00 | 1:30 | Rodrigo | Testes, cobertura, Ruff, Radon, relatório de qualidade |
| 5 | 6:00–9:30 | 3:30 | Thales | Fluxo do cliente no Swagger e em `/demo/` |
| 6 | 9:30–11:30 | 2:00 | Pedro | Fluxo do operador |
| 7 | 11:30–13:00 | 1:30 | Rodrigo | Persistência no reinício, CI, E01 e E02 |
| 8 | 13:00–14:30 | 1:30 | Rômulo | Uso de agentes de IA, rastreabilidade, encerramento |

Tempo por pessoa: Rômulo 3:00, Pedro 3:30, Bruno 1:30, Rodrigo 3:00, Thales 3:30.

**Como gravar.** Os blocos 5, 6 e 7 usam a mesma API e o mesmo banco, nessa ordem: o operador vê o estoque que o cliente gastou, e o reinício mostra o que os dois gravaram. Gravem os três numa só chamada (Meet, Zoom ou Teams, com gravação), com a tela de quem roda a API (sugestão: Thales). Pedro e Rodrigo pedem o controle remoto da tela nos blocos deles, ou leem a fala enquanto Thales executa. Os blocos 1 a 4 e 8 podem ser gravados separados, cada um na própria máquina, e juntados na edição. Câmera ligada no começo de cada bloco ajuda a mostrar quem fala.

**Como ler.** O texto de "Fala (Script)" tem cerca de 140 palavras por minuto. Os números entre colchetes, como **[3]**, indicam o passo da tela que acompanha aquele trecho. Quando houver espera (testes rodando, preparo de 12 s), continue falando: o texto foi escrito para cobrir a espera.

---

## Tutorial: Como rodar a aplicação para a gravação
Faça isto uma vez, na máquina que vai gravar os blocos 5 a 7, antes de abrir a chamada. Leva uns 10 minutos.

1. **Pegue o commit certo.** No GitHub, aba Actions, confira que o último run de `main` está verde. Anote o hash curto do commit e o link do run; os dois vão na descrição do vídeo.
2. **Clone e instale**, numa pasta limpa, com Python 3.12:
   ```bash
   git clone https://github.com/romulorjr/Engenharia-de-Sistemas.git
   cd Engenharia-de-Sistemas
   python3.12 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install -e ".[dev]"
   ```
   ```powershell
   git clone https://github.com/romulorjr/Engenharia-de-Sistemas.git
   cd Engenharia-de-Sistemas
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip
   python -m pip install -e ".[dev]"
   ```
3. **Configure o ambiente**, no mesmo terminal em que a API vai subir. A aplicação não lê arquivo `.env`: as variáveis precisam estar exportadas.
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
4. **Zere o banco**, para começar com os seis reservatórios cheios, crédito R$ 0,00, nenhum pedido e os preços do PDF. Apague o arquivo; a API cria e preenche um novo na subida.
   ```bash
   rm -f video.db
   ```
   ```powershell
   Remove-Item video.db -ErrorAction SilentlyContinue
   ```
   Repita este passo antes de cada nova tentativa de gravação dos blocos 5 a 7.
5. **Suba a API**, sem `--reload` e sem `--workers` (o projeto usa um processo só):
   ```bash
   uvicorn maquina_cafe.api.app:create_app --factory
   ```
   Espere a linha `Application startup complete.` e `Uvicorn running on http://127.0.0.1:8000`. Deixe esse terminal aberto: é ele que aparece no bloco 5 e é ele que você para com Ctrl+C no bloco 7.
6. **Abra o navegador**, com zoom de 125% ou mais:
   - aba 1: Swagger em <http://localhost:8000/docs>;
   - aba 2: o mesmo Swagger, para o cancelamento do bloco 5 (precisa estar pronto antes de o preparo de 12 s acabar);
   - aba 3: a página de demonstração em <http://localhost:8000/demo/>.
   No Swagger, cada rota abre com um clique; o botão **Try it out** libera os campos, e **Execute** envia. O botão **Authorize**, no topo à direita, recebe o token do operador no bloco 6.
7. **Confira** antes de começar: na aba 1, `GET /status` → `{"estado": "PRONTA", "credito": 0.00}`; `GET /produtos` → as cinco bebidas, todas `"disponivel": true`. Se o crédito não for 0,00, pare a API (Ctrl+C), volte ao passo 4 e suba de novo.
8. **Segundo terminal**, na mesma pasta e com o ambiente ativado, para o comando do bloco 6 (falta de copos).
9. **Editor**: abra a pasta do repositório (VS Code ou outro) com fonte grande. Ligue a numeração de linhas; os blocos 2 e 3 pedem para destacar linhas.
10. **Feche notificações** (e-mail, chat, atualizações do sistema) e aumente a fonte do terminal.

Para os blocos 2, 3 e 4, quem apresenta precisa só dos passos 2 e 9 (clone, instalação e editor); os testes não usam o `video.db`.

---

## Block 1 — Opening
### Quem fala e Tempo
Rômulo, 0:00–1:30.

### O que mostrar na tela (Screen)
1. A câmera do Rômulo, por 5 segundos, e depois a tela.
2. GitHub, página inicial do repositório `romulorjr/Engenharia-de-Sistemas`, com o README aparecendo.
3. No README, role até a seção "Escopo" e depois até "Equipe".
4. Role até "Stack e arquitetura".
5. Abra `docs/video/roteiro.md` e mostre a tabela "Division".

### Fala (Script)
**[1]** Olá. Eu sou o Rômulo, e este é o projeto da máquina de café automática da disciplina de Engenharia de Sistemas.

**[2]** O PDF descreve uma máquina com cinco bebidas, seis reservatórios de ingredientes, crédito inserido em moedas e notas, pedidos com açúcar a gosto, quatro estados de funcionamento e um operador que faz a manutenção. São doze regras de negócio, da RN01 à RN12.

**[3]** Nós implementamos a máquina como uma API REST. A API faz o papel do painel: o cliente e o operador chamam as rotas pelo Swagger, pelo Postman ou pela página de demonstração. Toda regra fica no servidor. O grupo é formado por Bruno, Pedro, Rodrigo, Thales e por mim.

**[4]** A stack é Python 3.12 com FastAPI, banco SQLite acessado pelo SQLAlchemy, migrações com Alembic, testes com pytest, análise estática com Ruff e Radon, e integração contínua no GitHub Actions.

**[5]** O vídeo está dividido em oito blocos. O Pedro mostra a arquitetura, o Bruno uma regra de negócio e o teste dela, o Rodrigo os testes e a qualidade, o Thales o fluxo do cliente, o Pedro volta com o operador, o Rodrigo mostra a persistência e a CI, e eu fecho falando do processo. Tudo o que aparece aqui roda no commit indicado na descrição do vídeo.

---

## Block 2 — Architecture
### Quem fala e Tempo
Pedro, 1:30–3:00.

### O que mostrar na tela (Screen)
1. A câmera do Pedro, por 5 segundos. No editor, abra `docs/documento-de-projeto.md` e role até "3. Diagrama de componentes", com o diagrama renderizado (pré-visualização do Markdown no editor ou a página do arquivo no GitHub).
2. No painel de arquivos, expanda `src/maquina_cafe/` e mostre as quatro pastas: `api/`, `services/`, `domain/`, `persistence/`.
3. Abra `tests/unit/test_architecture.py` e destaque as linhas 19 a 33 (o dicionário `FORBIDDEN`).
4. Abra `src/maquina_cafe/services/unit_of_work.py` e destaque as linhas 54 a 63 (`UnitOfWork`). Depois abra `src/maquina_cafe/persistence/unit_of_work.py` e destaque as linhas 44 a 52 (`__exit__`: commit ou rollback).
5. Abra `src/maquina_cafe/domain/state.py` e destaque as linhas 28 a 38 (`TRANSICOES`).
6. No terminal, rode:
   ```bash
   python -m pytest -q tests/unit/test_architecture.py tests/unit/test_state.py
   ```
   Espere `111 passed`.

### Fala (Script)
**[1]** Eu sou o Pedro, e vou mostrar como o código está organizado. O sistema tem quatro camadas, que aparecem neste diagrama do documento de projeto.

**[2]** A camada `api` recebe o JSON e devolve a resposta: as rotas são finas. A camada `services` abre a transação e coordena a operação. O `domain` tem as regras de negócio, sem saber nada de HTTP nem de banco. E a `persistence` é a única que conhece SQL.

**[3]** Essa separação não depende só de disciplina. Este teste lê os imports de cada arquivo e falha se, por exemplo, o domínio importar FastAPI ou SQLAlchemy.

**[4]** Para o banco usamos dois padrões de projeto, registrados no ADR 0002: Repository e Unidade de Trabalho. Cada operação abre uma unidade de trabalho; se tudo der certo, ela faz commit, e se der qualquer erro, rollback. Ou grava tudo, ou não grava nada. No SQLite a transação começa com `BEGIN IMMEDIATE`, então duas escritas ao mesmo tempo não se atropelam.

**[5]** Os estados da máquina ficam numa tabela de transições, decidida no ADR 0008. São sete transições permitidas entre quatro estados. Qualquer outra combinação responde 409, estado inválido. Consideramos o padrão State, mas a tabela é menor e mais fácil de testar.

**[6]** Rodando esses testes: são 111, e eles cobrem os 24 pares de estado e evento.

---

## Block 3 — Business rule and its test
### Quem fala e Tempo
Bruno, 3:00–4:30.

### O que mostrar na tela (Screen)
1. A câmera do Bruno, por 5 segundos. No editor, abra `src/maquina_cafe/domain/order.py` e destaque as linhas 80 a 116 (`aceitar_pedido`). Depois destaque só as linhas 94 a 99 (as três verificações).
2. Abra `tests/unit/test_order.py` e destaque as linhas 33 a 49 (`test_accept_order_pdf_example`).
3. No mesmo arquivo, destaque as linhas 52 a 60 (`test_accept_order_check_order`).
4. Abra `src/maquina_cafe/services/orders.py` e destaque as linhas 38 a 53 (`PedidoService.criar`).
5. Abra `tests/integration/test_orders_api.py` e destaque as linhas 149 a 161 (`test_order_rollback_on_midway_failure`).
6. No terminal, rode os dois comandos:
   ```bash
   python -m pytest -v tests/unit/test_order.py -k "pdf_example or check_order"
   python -m pytest -v tests/integration/test_orders_api.py -k rollback
   ```
   Espere três linhas com `PASSED`.

### Fala (Script)
**[1]** Eu sou o Bruno, e vou mostrar uma regra de negócio e o teste que prova que ela funciona: a aceitação do pedido, que cobre a RN02 e a RN03. A função `aceitar_pedido` faz três verificações, nesta ordem: primeiro o estado da máquina, depois o crédito, depois o estoque. A primeira regra violada vira o erro, como definimos no ADR 0003.

**[2]** O exemplo do PDF virou teste. Com dez reais de crédito, um cappuccino com duas porções de açúcar deixa três reais e cinquenta de crédito, e desconta do estoque quarenta mililitros de água, oito gramas de café, cem de leite, cinco de chocolate, dez de açúcar e um copo. O teste confere cada um desses números.

**[3]** Este outro teste monta uma máquina sem crédito e sem copo ao mesmo tempo, e confere que o erro devolvido é o de crédito. Assim a ordem das verificações também fica garantida.

**[4]** No serviço, tudo acontece dentro de uma unidade de trabalho: o débito do crédito, a baixa do estoque, a mudança de estado e o registro do pedido.

**[5]** E este teste de integração prova a RN03: ele força uma falha no meio da gravação e confere que nada mudou no banco.

**[6]** Rodando: os três testes passam.

---

## Block 4 — Tests and quality
### Quem fala e Tempo
Rodrigo, 4:30–6:00.

### O que mostrar na tela (Screen)
1. A câmera do Rodrigo, por 5 segundos. No terminal, rode e deixe rodando enquanto fala (leva de 30 s a 1 min):
   ```bash
   python -m pytest --cov=src/maquina_cafe --cov-branch --cov-report=term-missing:skip-covered --cov-fail-under=75 -q
   ```
   No fim, destaque `674 passed` e a linha `TOTAL    1437      0    168      0   100%`.
2. Rode, um depois do outro:
   ```bash
   ruff check .
   ruff format --check .
   python scripts/ci/radon_gate.py src
   ```
   Esperado: `All checks passed!`, `210 files already formatted` e `Radon: 0 falha(s), 0 aviso(s) de classe C.`
3. Abra `docs/testes/caixa-preta.md` e role pela seção "RN01".
4. Abra `docs/quality-report.md` e mostre as seções "Histórico por milestone" e "Conclusão".

### Fala (Script)
**[1]** Eu sou o Rodrigo, e vou mostrar como sabemos que o código funciona. Este comando roda a suíte inteira com medição de cobertura. São 674 testes: 397 unitários, que testam o domínio e os serviços isolados, e 277 de integração, que sobem a aplicação e usam um banco SQLite de verdade. A cobertura é de cem por cento das linhas e cem por cento dos ramos. A CI exige pelo menos setenta e cinco por cento, e falha se ficar abaixo disso.

**[2]** Depois, a análise estática. O Ruff verifica o lint e a formatação. O Radon mede a complexidade ciclomática de cada função e o índice de manutenibilidade de cada módulo. Este script quebra a CI se alguma função passar do limite, e avisa quando ela começa a ficar complexa.

**[3]** Os testes seguem critérios de caixa-preta para cada regra: partições de equivalência, valores-limite e transições de estado. Este documento lista os critérios e o nome do teste que cobre cada um. Existe também um teste que falha se o documento citar um teste que não existe, então ele não fica desatualizado.

**[4]** O relatório de qualidade, que é a entrega E03, junta essas medições ao longo do projeto: número de testes, cobertura, resultados do Ruff e do Radon, os problemas que encontramos e como corrigimos.

---

## Block 5 — Customer flow
### Quem fala e Tempo
Thales, 6:00–9:30.

### O que mostrar na tela (Screen)
Banco zerado e API parada no começo do bloco (Tutorial, passos 4 e 5).
1. A câmera do Thales, por 5 segundos. No terminal, rode `uvicorn maquina_cafe.api.app:create_app --factory` e espere `Application startup complete.`
2. Aba 1 do Swagger: abra `GET /produtos`, **Try it out**, **Execute**. Destaque o cappuccino: `"preco": 6.50`, `"tempoPreparoSegundos": 12`.
3. `POST /credito` com `{"valor": 3.00}` → 400 `DADOS_INVALIDOS`, "Valor não aceito. Valores aceitos: R$ 0,50, R$ 1,00, R$ 2,00, R$ 5,00, R$ 10,00 e R$ 20,00." Depois `{"valor": 10.00}` → `{"credito": 10.00}`.
4. `POST /pedidos` com `{"produtoId": 4, "acucar": 2}` → 201 com `"id": 1`, `"status": "EM_PREPARO"`, `"creditoRestante": 3.50` e `previsaoTermino` 12 s depois, com `-03:00`.
5. Logo em seguida, `POST /pedidos` com `{"produtoId": 1, "acucar": 0}` → 409 `MAQUINA_OCUPADA`, "A máquina está preparando outra bebida."
6. `GET /pedidos/{id}` com `id` 1 → `"status": "EM_PREPARO"`. Espere a previsão de término passar e execute de novo → `"status": "CONCLUIDO"`. Depois `GET /status` → `{"estado": "PRONTA", "credito": 3.50}`.
7. `POST /pedidos` com `{"produtoId": 5, "acucar": 0}` → 402 `CREDITO_INSUFICIENTE`, "Crédito de R$ 3,50 não cobre o preço de R$ 7,00."
8. `POST /troco` → `{"valorDevolvido": 3.50, "credito": 0.00}`.
9. Cancelamento. **Antes de começar este passo**, na aba 2 abra `POST /pedidos/{id}/cancelar`, clique **Try it out** e preencha `id` 2, sem executar. Na aba 1:
   - `POST /credito` com `{"valor": 5.00}` e depois `{"valor": 2.00}` → `{"credito": 7.00}`;
   - `POST /pedidos` com `{"produtoId": 5, "acucar": 0}` → 201, `"id": 2`, `"creditoRestante": 0.00`;
   - vá para a aba 2 e clique **Execute** antes de 12 s → `{"id": 2, "status": "CANCELADO", "valorDevolvido": 7.00, "credito": 7.00}`;
   - volte à aba 1: `POST /troco` → `{"valorDevolvido": 7.00, "credito": 0.00}`.
10. Aba 3, `/demo/`, por uns 20 s: o mesmo cardápio, estado PRONTA e crédito R$ 0,00.

### Fala (Script)
**[1]** Eu sou o Thales, e vou mostrar o fluxo do cliente, com os números do exemplo do PDF. Na primeira subida, a API cria o banco, aplica as migrações e enche os seis reservatórios.

**[2]** O cardápio vem da rota `GET /produtos`: as cinco bebidas, com preço, tempo de preparo e se estão disponíveis. A disponibilidade é calculada pelo estoque atual. O cappuccino custa seis e cinquenta e leva doze segundos.

**[3]** Primeiro, um valor que a máquina não aceita: três reais. A resposta é 400, com a lista dos valores aceitos. Essa é a RN01. Agora dez reais, que é aceito: o crédito fica em dez.

**[4]** Peço um cappuccino com duas porções de açúcar. A resposta é 201: o pedido número 1 está em preparo, sobram três e cinquenta de crédito, e a previsão de término é daqui a doze segundos.

**[5]** Se eu tentar outro pedido agora, a máquina recusa com 409: ela prepara um pedido por vez. É a RN04.

**[6]** Consultando o pedido, ele ainda está em preparo. A API não tem um relógio rodando em segundo plano: a primeira requisição depois do prazo conclui o pedido, na mesma transação. Pronto, agora ele aparece como concluído, e a máquina voltou ao estado PRONTA, com três e cinquenta de crédito.

**[7]** Com três e cinquenta eu não consigo um chocolate quente de sete reais. A resposta é 402, e a mensagem diz exatamente o que falta. Repare que todo erro tem o mesmo formato: um código e uma mensagem.

**[8]** Peço o troco, e a máquina devolve os três e cinquenta. Essa é a RN06: o troco devolve todo o saldo, a qualquer momento.

**[9]** Por último, o cancelamento, que é a RN05. Coloco sete reais, peço um chocolate quente e cancelo antes de ficar pronto. O preço volta para o crédito, mas os ingredientes não voltam para o estoque, porque já foram usados. O Pedro vai mostrar isso no estoque daqui a pouco. Peço o troco de novo para zerar.

**[10]** E esta é a página de demonstração. Ela é só mais um cliente da mesma API: chama as mesmas rotas e não tem nenhuma regra própria.

---

## Block 6 — Operator flow
### Quem fala e Tempo
Pedro, 9:30–11:30.

### O que mostrar na tela (Screen)
Mesma API e mesmo banco do bloco 5, sem reiniciar.
1. Aba 1 do Swagger: `GET /operador/estoque` sem token → 401 `NAO_AUTORIZADO`, "Token ausente ou inválido."
2. `POST /operador/login` com `{"usuario": "operador", "senha": "senha-do-video"}` → 200 com `token`, `"tipo": "Bearer"` e `expiraEm`. Copie o token, clique **Authorize**, cole e confirme.
3. `GET /operador/estoque` → água 1910, café 492, leite 780, chocolate 365, açúcar 290, copos 48, todos `"nivelBaixo": false`.
4. No segundo terminal, rode (o mesmo comando serve no bash e no PowerShell):
   ```bash
   python -c "import sqlite3; c = sqlite3.connect('video.db'); c.execute('UPDATE reservatorio SET quantidade = ? WHERE item = ?', (9, 'copos')); c.commit()"
   ```
   Volte ao Swagger: `GET /operador/estoque` → copos `"atual": 9`, `"nivelBaixo": true`.
5. `POST /operador/estoque/reabastecer` com `{"item": "copos", "quantidade": 41}` → 409 `ESTADO_INVALIDO`.
6. `POST /operador/manutencao` com `{"acao": "ENTRAR"}` → `{"estado": "MANUTENCAO"}`.
7. `POST /operador/estoque/reabastecer` com `{"item": "copos", "quantidade": 41}` → `"atual": 50`. De novo com `{"item": "copos", "quantidade": 1}` → 422 `CAPACIDADE_EXCEDIDA`, "A reposição ultrapassa a capacidade do reservatório: copos 50 + 1 > 50 unidades."
8. `POST /operador/limpeza` → `{"estado": "MANUTENCAO", "preparosDesdeLimpeza": 0}`.
9. `POST /operador/manutencao` com `{"acao": "SAIR"}` → `{"estado": "PRONTA"}`.
10. `PUT /operador/produtos/{id}/preco` com `id` 4 e `{"preco": 6.75}` → cappuccino `"preco": 6.75`. Depois `GET /produtos` mostra o preço novo.
11. `GET /operador/relatorio` com `from` e `to` do dia da gravação, por exemplo `2026-12-09T00:00:00` e `2026-12-09T23:59:59` → `"quantidadeTotal": 1`, `"faturamentoTotal": 6.50` e uma linha do cappuccino.

### Fala (Script)
**[1]** Agora o lado do operador. Sem token, qualquer rota do operador responde 401. Essa é a RN11: as operações do operador exigem autenticação.

**[2]** O login devolve um token JWT, válido por uma hora e assinado com um segredo do ambiente. Colo o token no Authorize, e o Swagger passa a enviá-lo.

**[3]** O estoque mostra os seis reservatórios. Saíram os ingredientes do cappuccino e também os do chocolate cancelado.

**[4]** Para mostrar o alerta sem fazer dezenas de pedidos, coloco direto no banco nove copos. O alerta liga abaixo do limiar do PDF, que para copos é dez.

**[5]** Se eu tentar reabastecer agora, a máquina recusa com 409: reabastecer só em manutenção.

**[6]** Então entro em manutenção, e o cliente fica bloqueado.

**[7]** Reponho quarenta e um copos e chego a cinquenta, a capacidade. Mais um dá 422: a reposição que passaria da capacidade é recusada inteira. É a RN09.

**[8]** Registro a limpeza, e o contador de preparos volta a zero. Pela RN07, com trinta preparos sem limpeza a máquina fica bloqueada; o teste `test_cleaning_cycle` prova esse ciclo.

**[9]** Saio da manutenção, e a máquina volta a PRONTA, como manda a RN08.

**[10]** Altero o preço do cappuccino para seis e setenta e cinco, e o cardápio do cliente já mostra o valor novo. É a RN10.

**[11]** Por fim, o relatório do dia, a RN12: uma bebida e seis e cinquenta de faturamento. Conta o preço cobrado, não o novo, e o pedido cancelado fica de fora.

---

## Block 7 — Persistence, CI, E01 and E02
### Quem fala e Tempo
Rodrigo, 11:30–13:00.

### O que mostrar na tela (Screen)
Mesma API e mesmo banco dos blocos 5 e 6.
1. Swagger: `POST /credito` com `{"valor": 2.00}` → `{"credito": 2.00}`.
2. Terminal da API: Ctrl+C. Rode de novo `uvicorn maquina_cafe.api.app:create_app --factory` e espere `Application startup complete.`
3. Swagger, sem fazer login de novo:
   - `GET /status` → `{"estado": "PRONTA", "credito": 2.00}`;
   - `GET /operador/estoque` → copos 50, o resto igual ao bloco 6;
   - `GET /pedidos/{id}` com `id` 1 → `"status": "CONCLUIDO"`;
   - `GET /produtos` → cappuccino 6.75.
4. GitHub, aba Actions: abra o run verde do commit gravado, clique no job `testes-e-analise` e passe pelas etapas: Ruff (lint), Ruff (formatação), Testes e cobertura, Radon, Pacote, Fumaça (uvicorn). Role até o fim e mostre o artefato `relatorios-qualidade`.
5. GitHub ou editor: `README.md`, seções "Executar localmente" e "Testes"; depois `docs/api/openapi.yaml`; depois `docs/api/postman/maquina-cafe.postman_collection.json`.

### Fala (Script)
**[1]** Para mostrar a persistência, eu insiro dois reais de crédito.

**[2]** Agora eu desligo a API e ligo de novo, como se a máquina tivesse sido reiniciada.

**[3]** O crédito continua em dois reais, o estoque tem os copos que o Pedro repôs, o pedido 1 continua concluído e o preço novo continua valendo. Nem precisei fazer login de novo: o segredo do token é o mesmo. Tudo fica no SQLite, e os testes de reinício cobrem também a queda no meio de um preparo.

**[4]** Esta é a integração contínua. A cada pull request e a cada push na `main`, o GitHub Actions roda o Ruff, os testes com cobertura, o Radon, monta o pacote e faz um teste de fumaça subindo a API de verdade. A regra da `main` exige essa verificação verde e a aprovação de outro integrante antes de qualquer merge. Não há implantação automática: a entrega é o repositório.

**[5]** A entrega E01 é o README, com os comandos de instalação, execução, testes e análise, para Linux e para Windows. A E02 é a API documentada: o Swagger que usamos no vídeo, o contrato OpenAPI das catorze rotas e uma coleção Postman com vinte e três requisições. Dois testes conferem que o contrato e a coleção batem com a API.

---

## Block 8 — AI agents, traceability and closing
### Quem fala e Tempo
Rômulo, 13:00–14:30.

### O que mostrar na tela (Screen)
1. A câmera do Rômulo, por 5 segundos. No GitHub, abra `docs/contributions.md` e role pelas seções "Uso de agente de IA" e "Fase de revisão e validação".
2. Na mesma página, role até "Registro de mudanças".
3. Aba Pull requests, filtro "Closed". Abra um PR de código que entrou em `main` (por exemplo, o #58, `GET /produtos`) e mostre: a descrição, a aprovação de um integrante na aba "Conversation" e o check verde.
4. Abra `docs/rastreabilidade.md` e role pela tabela até as linhas de RN01 a RN12.
5. Abra a issue #53.
6. Volte à câmera para a despedida.

### Fala (Script)
**[1]** Para fechar, o processo. Usamos dois agentes de inteligência artificial. O Kiro gerou código, testes e documentação em sessões que eu abri; os commits dele aparecem com o autor "Kiro Agent". O Claude ajudou nas revisões, na documentação e no relatório de qualidade. As decisões de produto e de escopo, a revisão e a validação ficaram com o grupo.

**[2]** Cada mudança está registrada aqui, com o pull request, a issue e quem revisou.

**[3]** Desde que ativamos a proteção da `main`, no fim de novembro, nenhum pull request entrou sem a aprovação de outro integrante e sem a CI verde. Os dois primeiros, antes disso, entraram sem revisão, e isso está registrado como lacuna de governança. Os de código tiveram no máximo quatrocentas linhas, para caber numa revisão de verdade.

**[4]** A matriz de rastreabilidade liga cada regra do PDF à issue, ao código, ao teste e ao pull request que entrou na `main`. É dela que cada integrante tira os pull requests da própria declaração.

**[5]** E esta issue acompanhou a fila de revisão e merge do começo ao fim.

**[6]** As limitações conhecidas estão documentadas: a API roda em um processo só, e o JavaScript da página de demonstração não entra na medição de cobertura. O código, os testes e toda a documentação estão no repositório do link na descrição. Obrigado.

---

## Plano B durante a gravação
- **Perdeu a janela de 12 s do cancelamento:** o pedido 2 conclui e o crédito fica em 0,00. Insira R$ 5,00 e R$ 2,00 de novo, peça outro chocolate (`id` 3) e cancele o 3. No bloco 6, os números do estoque mudam.
- **O comando do passo 4 do bloco 6 falhou:** pule a simulação e mostre `python -m pytest -v tests/integration/test_stock_api.py -k low_levels`.
- **Algo saiu do roteiro nos blocos 5 a 7:** pare a API, apague `video.db` (Tutorial, passo 4) e recomece do bloco 5.
- **A fala ficou longa:** corte as frases que explicam o porquê; mantenha as respostas e os números.

## Depois de gravar
- Conferir a duração (meta 14:30; o PDF aceita de 10 a 15 minutos), o áudio e se o terminal está legível.
- Publicar num link que abra sem login. Colocar o link, o hash do commit e o run da CI no README (seção "Cronograma e entregas") e no [checklist de entrega](../entrega/checklist.md).
- Cada integrante registra na própria página de `docs/contribuicoes/` o bloco que apresentou; quem gravou e editou anota isso em `docs/contributions.md`.
