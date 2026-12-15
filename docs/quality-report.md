# Relatório de qualidade (E03)

Entrega E03 do PDF: relatório de 1 a 2 páginas com cobertura de testes, resultado da análise estática, code smells e métricas. Issue [#20](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/20). Só entram números medidos pela CI ou por comando reproduzível.

**Versão final, 14/12/2026.** Medição da CI de `main` no commit `3d0c2a1` ([run 49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676)), com o código completo: as regras RN01 a RN12, as 14 rotas do PDF e a página `/demo/`. Todas as etapas do job `testes-e-analise` passaram.

## 1. Resultado final
| Métrica | Resultado | Limite que reprova a CI |
|---|---|---|
| Testes | 674 passaram (397 unitários, 277 de integração), 0 falhas, 0 ignorados, em 49 arquivos de teste | qualquer falha ou nenhum teste coletado |
| Cobertura de linhas | 100% (1437 de 1437) | total abaixo de 75% (`--cov-fail-under=75`, linhas e ramos somados) |
| Cobertura de ramos | 100% (168 de 168) | idem |
| Ruff, lint | 0 erros | qualquer erro |
| Ruff, formatação | 210 arquivos já formatados | qualquer arquivo a formatar |
| Complexidade ciclomática (Radon) | 258 blocos, média A (1,79): 249 em A, 9 em B, nenhum em C ou pior. Maior: `Settings.from_env`, B (10) | bloco em D ou pior (≥ 21); classe C (11–20) só avisa |
| Índice de manutenibilidade (Radon) | 56 módulos, todos em A. Menor: `api/errors.py`, 43,18 | módulo abaixo de A |
| Camadas | `tests/unit/test_architecture.py`, 64 casos: nenhum import proibido entre `api`, `services`, `domain` e `persistence` | import proibido |
| Pacote | o wheel contém as migrações e os três arquivos de `/demo/` | arquivo ausente do wheel |
| Fumaça | `uvicorn` respondeu 200 em `/openapi.json` | sem 200 em 15 s |

A cobertura não exclui nenhum módulo nem linha: a única regra de exclusão do `pyproject.toml`, `if TYPE_CHECKING:`, não aparece no código. Versões da CI (artefato `pip-freeze.txt`): Python 3.12.16, FastAPI 0.165.0, Starlette 1.10.0, Pydantic 2.14.4, SQLAlchemy 2.1.9, Alembic 1.20.1, PyJWT 2.15.1, Uvicorn 0.54.0, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, HTTPX 0.29.0, Ruff 0.17.6, Radon 6.0.1.

## 2. Como medir
Mesmos comandos da CI ([workflow](../.github/workflows/ci.yml)), com o ambiente do README ativado. Limites no [ADR 0006](adr/0006-estrategia-de-testes.md).

```bash
ruff check .
ruff format --check .
python -m pytest --cov=src/maquina_cafe --cov-branch --cov-report=term-missing --cov-fail-under=75
python scripts/ci/radon_gate.py src     # grava radon-cc.txt, radon-mi.txt e radon-gate.json
python scripts/ci/smoke.py
```

A etapa "Pacote" roda `python -m pip wheel . --no-deps --wheel-dir dist` e procura no wheel `env.py`, `script.py.mako`, `0001_initial_schema.py`, `index.html`, `app.js` e `style.css`. Cada execução publica o artefato `relatorios-qualidade` (`coverage.xml`, `pytest-junit.xml`, `radon-*.txt`, `radon-gate.json`, `pip-freeze.txt`) e um resumo na página do run.

## 3. Portões de qualidade
- O job `testes-e-analise` roda em cada PR e em cada push em `main`, num ambiente novo do GitHub Actions (Ubuntu, Python 3.12), que instala o projeto com `pip install -e ".[dev]"`.
- Depois da instalação, todas as etapas rodam mesmo que uma anterior falhe, e qualquer falha deixa o job vermelho. Duas execuções mostram isso: o run [46015179174](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46015179174) (27/11, teste quebrado de propósito e revertido em seguida) e o run [47395212462](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/47395212462) (push em `main` de 04/12: o `opentelemetry-api` 1.46.0, dependência indireta do FastAPI, quebrou toda requisição; 89 testes falharam, 8 deram erro e a fumaça falhou). O [#70](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/70) limitou a dependência a `<1.46`, e `main` voltou ao verde em 07/12 (run [47916542000](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/47916542000)).
- O ruleset "Proteção da Main", ativo desde 29/11/2026 ([#27](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/27)), só deixa entrar em `main` um PR com o check `testes-e-analise` verde, a branch atualizada e 1 aprovação de outro integrante.

## 4. O que os testes verificam
- **Unitários (397):** regras do domínio sem banco nem HTTP (tabela de estados com os 24 pares estado × evento, crédito, pedido, cancelamento, reabastecimento, relatório), serviços com unidade de trabalho em memória, configuração, token JWT, dinheiro, mapeamento de erros, scripts da CI, camadas e referências da documentação.
- **Integração (277):** as 14 rotas pela aplicação completa (`TestClient`) com SQLite em arquivo temporário; migrações para cima e para baixo; commit e rollback da unidade de trabalho; dois pedidos simultâneos em conexões independentes, 20 vezes (`test_order_atomicity_and_concurrency`); reinício e recuperação (`test_restart_recovery.py`); contrato OpenAPI (`test_openapi_contract`); as 23 requisições da coleção Postman (`test_postman_collection_runs_end_to_end`); estrutura da página `/demo/` (`test_demo_page.py`).
- **Caixa-preta:** partições, valores-limite e transições de RN01 a RN12 e da persistência em [docs/testes/caixa-preta.md](testes/caixa-preta.md), com 84 testes citados. `tests/unit/test_docs_references.py` falha se o documento citar um teste que não existe.
- **Tempo:** preparo e token usam um relógio falso injetado; nenhum teste usa `sleep` (ADR 0006).

## 5. Evolução em `main`
Run do push em `main` depois de cada merge relevante. A cobertura foi de 100% em todos os runs verdes.

| Data | Merge | Testes (unit / integ.) | Linhas | Ramos | CC média | Módulos (MI A) | Run |
|---|---|---|---|---|---|---|---|
| 29/11 | [#29](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/29) aplicação base e CI | 46 (41 / 5) | 33 | 4 | A (2,20) | 7 | [46298674540](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46298674540) |
| 30/11 | [#32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) contrato de erros e dinheiro | 219 (152 / 67) | 285 | 66 | A (2,24) | 13 | [46433616946](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46433616946) |
| 30/11 | [#46](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/46) login, primeira rota do PDF | 308 (203 / 105) | 534 | 90 | A (2,08) | 27 | [46542358512](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46542358512) |
| 01/12 | [#55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55) a API abre e inicializa o banco | 438 (314 / 124) | 759 | 120 | A (2,01) | 36 | [46792260263](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46792260263) |
| 07/12 | [#60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60) troco, depois do #70 | 495 (338 / 157) | 981 | 138 | A (1,91) | 44 | [47916982293](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/47916982293) |
| 09/12 | [#73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) pedidos, preparo, cancelamento, manutenção, estoque | 595 (375 / 220) | 1287 | 158 | A (1,80) | 53 | [48319944813](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/48319944813) |
| 09/12 | [#84](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/84) última rota de operador na `/demo/` | 674 (397 / 277) | 1437 | 168 | A (1,79) | 56 | [48379203608](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/48379203608) |
| 12/12 | [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) painel de máquina na `/demo/` | 674 (397 / 277) | 1437 | 168 | A (1,79) | 56 | [49044500172](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49044500172) |
| 14/12 | [#85](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/85) e [#89](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/89), só documentação | 674 (397 / 277) | 1437 | 168 | A (1,79) | 56 | [49404664676](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/49404664676) |

As medições por PR feitas entre 27 e 30/11 continuam no histórico deste arquivo (`git log -p docs/quality-report.md`).

## 6. Code smells, dívida técnica e limitações
| Item | Situação |
|---|---|
| `StarletteDeprecationWarning`: o Starlette 1.10 pede `httpx2` no `TestClient` | 1 aviso por execução, sem falha. [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) adiada pela decisão de 28/11: só agir se o aviso virar erro ou bloquear uma atualização |
| Teto `opentelemetry-api<1.46` | Dependência indireta limitada por incompatibilidade com o FastAPI 0.165.0 ([#70](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/70), adendo de 04/12 ao ADR 0006). Retirar quando uma versão nova do FastAPI aceitar a 1.46 |
| Maior complexidade: `Settings.from_env`, B (10) | Lê e valida as variáveis de ambiente. Abaixo da faixa de aviso (C) |
| Menor manutenibilidade: `api/errors.py`, A (43,18) | Reúne o mapeamento das 12 exceções de domínio e os tradutores de erro do ADR 0003. Continua em A |
| JavaScript da `/demo/` fora da cobertura | A cobertura mede só Python. A página tem testes estruturais (`test_demo_page.py`) e um roteiro manual de 28 passos em Chrome headless, descrito no [#88](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/88) |
| Exemplos do parâmetro `to` no OpenAPI gerado | Repetem os de `from`, porque o tipo `Instante` de `api/routes/report.py` tem um só exemplo. O contrato [docs/api/openapi.yaml](api/openapi.yaml) tem exemplos próprios para `to`. Não muda o comportamento |
| `.github/branch-protection-main.json` | Obsoleto desde 29/11 (a proteção de `main` é o ruleset); a remoção continua pendente ([configuração do GitHub](configuracao-github.md)) |
| Limitações aceitas nos ADRs | Um único processo do `uvicorn`, porque as migrações rodam na subida (ADR 0001, adendo de 29/11); `BEGIN IMMEDIATE` serializa as escritas no SQLite (ADR 0002); valores monetários com mais de 15 algarismos são arredondados pelo parser JSON antes da validação (ADR 0007) |

Corrigidos durante o projeto: duas linhas sem teste e um aviso de chave HS512 curta no PR #40 (run [46438991327](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46438991327), 99,29%), corrigidos no commit 88b4722; o teste de bloqueio do SQLite, que não distinguia `BEGIN IMMEDIATE` de `BEGIN` e foi reescrito em 30/11 (desvio 3 da [spec da #4](../.kiro/specs/4-banco-inicializacao/design.md)); a quebra de `main` de 04/12 pelo `opentelemetry-api`, resolvida no #70.

## 7. Conclusão
A meta do PDF, cobertura de pelo menos 75%, foi superada: 100% das linhas (1437) e dos ramos (168) de `src/maquina_cafe`, sem excluir módulos, em 674 testes (397 unitários e 277 de integração) que passam na CI de `main`. A análise estática não aponta problema: Ruff sem erros de lint nem de formatação; complexidade média A (1,79), com o bloco mais complexo em B (10) e nenhum aviso de classe C; os 56 módulos com índice de manutenibilidade A. O teste de camadas, a etapa do pacote e a fumaça com `uvicorn` também passam.

Esses limites quebram o build e são os mesmos decididos em 27/11 (ADR 0006); a CI ficou vermelha nas duas vezes em que algo quebrou (runs 46015179174 e 47395212462). Cobertura de 100% mostra que todo o código Python foi executado por algum teste, mas não prova a ausência de defeitos. Por isso a suíte também tem critérios de caixa-preta por regra, um teste de pedidos concorrentes em conexões independentes e testes de reinício. Ficam como pontos de atenção o aviso de depreciação do `TestClient` (#30), o teto do `opentelemetry-api`, o JavaScript da `/demo/` fora da medição e as limitações aceitas nos ADRs (um único processo, escritas serializadas).
