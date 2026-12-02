# Roteiro do vídeo de demonstração (E07)

Issue: [#35](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/35) "Vídeo de demonstração (E07)". O PDF pede um vídeo de 10 a 15 minutos "mostrando o código, a execução dos testes e as chamadas", que pode ser gravado e narrado por uma pessoa só.

Status: **roteiro** (01/12/2026). Grave só quando todas as rotas estiverem em `main` com a CI verde.

## Antes de gravar
1. Escolha o commit: o último de `main` com a CI verde. Anote o hash curto e o link do run; os dois vão na descrição do vídeo.
2. Em uma pasta limpa: `git clone`, ambiente virtual e `python -m pip install -e ".[dev]"` (README, "Executar localmente").
3. Exporte as variáveis do operador (README) e use um banco novo: `export MAQUINA_CAFE_DATABASE_URL=sqlite:///video.db` (PowerShell: `$env:MAQUINA_CAFE_DATABASE_URL = "sqlite:///video.db"`). Apague `video.db` antes de cada tentativa.
4. Abra antes: o editor com `src/maquina_cafe/`, um terminal na raiz e o navegador em <http://127.0.0.1:8000/docs>.
5. Feche notificações e aumente a fonte do terminal e do editor.

## Roteiro (cerca de 13 minutos)
| Tempo | Mostrar | Dizer (resumo) | Requisito |
|---|---|---|---|
| 0:00–0:45 | README (escopo, stack) | O que é a máquina, as cinco bebidas, a API como painel | E01 |
| 0:45–2:30 | Pastas `api/`, `services/`, `domain/`, `persistence/`; `docs/arquitetura.md` (diagrama) | Rota fina, regra no domínio, transação no serviço, SQL só na persistência; `test_architecture.py` impede import proibido | PDF seção 3, E04 |
| 2:30–3:30 | `domain/state.py` (tabela de sete transições) e ADR 0008 | Por que tabela e não o padrão State; Repository e Unit of Work (ADR 0002) | E04 |
| 3:30–4:30 | `domain/order.py` (`aceitar_pedido`) e `tests/unit/test_order.py` (`test_accept_order_pdf_example`) | Uma regra de negócio e o teste que a prova, com o exemplo do PDF | RN02, RN03 |
| 4:30–6:00 | Terminal: `python -m pytest --cov=src/maquina_cafe --cov-branch --cov-report=term-missing --cov-fail-under=75`, depois `ruff check .` e `python scripts/ci/radon_gate.py src` | Número de testes, cobertura, Ruff, Radon; relatório em `docs/quality-report.md` | E03 |
| 6:00–6:30 | Terminal: `uvicorn maquina_cafe.api.app:create_app --factory` | A API cria o banco e enche os reservatórios na primeira subida | EST01, ENG-PERSIST |
| 6:30–10:00 | Swagger, fluxo do PDF (abaixo) | Cada resposta, com os números do PDF | RN01–RN06 |
| 10:00–12:00 | Swagger, operador (abaixo) | Token, manutenção, reabastecimento, limpeza, preço, relatório | RN07–RN12 |
| 12:00–12:30 | Parar e subir a API de novo; `GET /status` e `GET /operador/estoque` | Nada se perde no reinício | ENG-PERSIST |
| 12:30–13:00 | GitHub: Actions (run verde do commit), PRs revisados | Onde estão as evidências; quem fez o quê (`docs/contribuicoes/`) | E05, E06 |

### Fluxo do cliente no Swagger (exemplos 1 a 7 do PDF)
1. `GET /produtos`: cinco bebidas, cappuccino R$ 6,50, todas disponíveis.
2. `POST /credito` `{"valor": 10.00}` → `{"credito": 10.00}`. Mostrar também `{"valor": 3.00}` → 400 (valor não aceito).
3. `POST /pedidos` `{"produtoId": 4, "acucar": 2}` → 201, crédito restante 3,50, previsão de término 12 s depois.
4. Logo em seguida, `POST /pedidos` `{"produtoId": 1, "acucar": 0}` → 409 `MAQUINA_OCUPADA`.
5. Depois de 12 s, `GET /pedidos/1` → `CONCLUIDO`.
6. `POST /pedidos` `{"produtoId": 5, "acucar": 0}` → 402 "Crédito de R$ 3,50 não cobre o preço de R$ 7,00."
7. `POST /troco` → `{"valorDevolvido": 3.50, "credito": 0.00}`.
8. Opcional: crédito, pedido e `POST /pedidos/{id}/cancelar` antes do fim (o preço volta, os ingredientes não).

### Fluxo do operador no Swagger
1. `GET /operador/estoque` sem token → 401 (exemplo 8 do PDF).
2. `POST /operador/login` com as credenciais do ambiente; botão "Authorize" com o token.
3. `GET /operador/estoque` → valores do exemplo 9 do PDF depois do cappuccino.
4. `POST /operador/manutencao` `{"acao": "ENTRAR"}`; `POST /operador/estoque/reabastecer` `{"item": "cafe", "quantidade": 8}` → 500 g; repetir com `quantidade` 1 → 422 `CAPACIDADE_EXCEDIDA`.
5. `POST /operador/limpeza` → contador zerado; `{"acao": "SAIR"}` → PRONTA.
6. `PUT /operador/produtos/4/preco` `{"preco": 6.75}`; `GET /produtos` mostra o preço novo.
7. `GET /operador/relatorio?from=2026-12-01T00:00:00&to=2026-12-31T23:59:59` (ajustar ao dia da gravação): o cappuccino concluído aparece; o cancelado, não.

Se a interface web (#33) estiver em `main`, os dois fluxos podem ser mostrados nela em vez do Swagger; o Swagger continua aparecendo pelo menos uma vez.

## Depois de gravar
- Conferir a duração (10 a 15 minutos), o áudio e a legibilidade do terminal.
- Publicar em um link que abra sem login; colocar o link, o hash do commit e o run da CI no README (seção "Cronograma e entregas") e no [checklist de entrega](../entrega/checklist.md).
- Registrar em `docs/contributions.md` quem gravou e editou.
