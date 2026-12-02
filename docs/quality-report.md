# Relatório de qualidade

Entrega E03 (1–2 páginas na versão final). Issue [#20](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/20). Atualizar a cada milestone com números medidos pela CI ou por comando reproduzível. Nunca registrar valor estimado como medido.

**Situação em 29/11/2026:** segunda medição, na CI do [PR #32](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/32) com a #18 (contrato de erros e dinheiro na API). O código medido é a aplicação base mais a camada de erros e dinheiro; ainda não há regras RN01–RN12. A cobertura de 100% reflete esse código, não a qualidade das regras de negócio, que ainda não existem.

## Como medir
Mesmos comandos da CI ([workflow](../.github/workflows/ci.yml), job `testes-e-analise`, Python 3.12). Limites no [ADR 0006](adr/0006-estrategia-de-testes.md).

| Métrica | Comando | Meta / limite |
|---|---|---|
| Cobertura de linhas e ramos | `python -m pytest --cov=src/maquina_cafe --cov-branch --cov-report=term-missing --cov-fail-under=75` | ≥ 75% global, sem excluir módulos (falha abaixo) |
| Lint | `ruff check .` | 0 erros (falha) |
| Formatação | `ruff format --check .` | 0 arquivos a formatar (falha) |
| Complexidade ciclomática | `python scripts/ci/radon_gate.py src` (`radon cc src -s -a`) | aviso em classe C (11–20); falha em classe D ou pior (≥ 21) |
| Índice de manutenibilidade | idem (`radon mi src -s`) | falha abaixo da classe A |
| Camadas | `tests/unit/test_architecture.py` | 0 imports proibidos (falha) |
| Inicialização | `python scripts/ci/smoke.py` | 200 em `/openapi.json` em até 15 s (falha) |

## Histórico por milestone
| Data | Milestone / PR | Testes (unit / integração) | Cobertura | Ruff | Radon | Observações |
|---|---|---|---|---|---|---|
| 30/11/2026 | M3 / PR #51 (#14 parte 1), run [46533133262](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46533133262) | 207 / 85 (292 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 444/444; ramos 82/82 | lint 0 erros; formatação OK | CC média A (2,22) em 76 blocos; maior B (10); 0 avisos C; 0 falhas. MI: 22 módulos, todos A | Regra de reabastecimento |
| 25/11/2026 | Estado inicial | 0 / 0 | não medida | não configurado | não medido | Apenas documentação |
| 30/11/2026 | M2 / PR #50 (#9 parte 1), run [46532846945](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46532846945) | 241 / 85 (326 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 452/452; ramos 78/78 | lint 0 erros; formatação OK | CC média A (2,19) em 78 blocos; maior B (10); 0 avisos C; 0 falhas. MI: 22 módulos, todos A | Tabela de transições (24 pares testados) |
| 30/11/2026 | M3 / PR #40 (#12 parte 1), run [46441767771](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46441767771) | 185 / 69 (254 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 348/348; ramos 74/74 | lint 0 erros; formatação: 73 arquivos já formatados | CC média A (2,38) em 64 blocos; maior novo: `Settings.from_env` B (10); `TokenService.verify` A (4); 0 avisos C; 0 falhas. MI: 15 módulos, todos A (menor: `api/errors.py` 44,40) | PyJWT 2.15.1. O run anterior ([46438991327](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46438991327), 99,29%) deixou duas linhas sem teste e um aviso de chave HS512 curta; corrigidos no commit 88b4722. Mesmo aviso do Starlette (#30). Duração do pytest: 2,56 s. Delta sobre o PR #32: +35 testes, +63 linhas e +8 ramos medidos |
| 30/11/2026 | M3 / PR #46 (#12 parte 2), run [46529475428](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46529475428) | 202 / 99 (301 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 488/488; ramos 84/84 | lint 0 erros; formatação OK | CC média A (2,12) em 84 blocos; maior B (10, `Settings.from_env`); 0 avisos C; 0 falhas. MI: 26 módulos, todos A (menor: `api/errors.py` 43,18) | Primeira rota do PDF (`POST /operador/login`). Duração do pytest: 4,24 s |
| 29/11/2026 | M2 / PR #32 (#18), run [46300398169](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46300398169) | 152 / 67 (219 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 285/285; ramos 66/66 | lint 0 erros; formatação: 67 arquivos já formatados | CC média A (2,24) em 51 blocos; maiores: `cents_from_reais` B (8), `encode_json` B (7), `_adjust_operation` B (6), `field_name` B (6); 0 avisos C; 0 falhas. MI: todos os módulos A (menor: `api/errors.py` 44,40) | Mesmo aviso de depreciação do Starlette (#30). Duração do pytest: 2,40 s. Delta: +173 testes, +252 linhas e +62 ramos medidos, cobertura mantida em 100% |
| 30/11/2026 | M2 / PR #49 (#7 parte 1), run [46532689205](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46532689205) | 218 / 85 (303 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 453/453; ramos 82/82 | lint 0 erros; formatação OK | CC média A (2,21) em 77 blocos; maior B (10); 0 avisos C; 0 falhas. MI: 23 módulos, todos A | Domínio do crédito |
| 30/11/2026 | M2 / #4 parte 1 (`feature/banco-esquema-inicializacao`), run [46441507430](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46441507430) | 160 / 83 (243 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 364/364; ramos 68/68; medida por pasta (`--cov=src/maquina_cafe`), agora com `migrations/env.py` e `0001_initial_schema.py` | lint 0 erros; formatação: 76 arquivos já formatados | CC média A (2,05) em 62 blocos; maiores inalterados (`cents_from_reais` B (8), `encode_json` B (7)); 0 avisos C; 0 falhas. MI: 19 módulos, todos A (menor: `api/errors.py` 44,40) | Novas versões resolvidas: SQLAlchemy 2.1.9, alembic 1.20.1, Mako 1.4.3, MarkupSafe 3.0.4, typing_extensions 4.16.0. Mesmo aviso do Starlette (#30). Duração do pytest: 4,34 s. Delta sobre o PR #32: +24 testes, +79 linhas e +2 ramos medidos |
| 30/11/2026 | M2 / PR #45 (#4 parte 2), run [46529227790](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46529227790) | 194 / 91 (285 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 473/473; ramos 82/82 | lint 0 erros; formatação OK | CC média A (2,15) em 81 blocos; maior B (10, `Settings.from_env`); 0 avisos C; 0 falhas. MI: 22 módulos, todos A (menor: `api/errors.py` 44,40) | Etapa nova "Pacote (migrações no wheel)" verde. Base: `main` com #38–#44. Duração do pytest: 2,99 s |
| 27/11/2026 | M1 / PR #29, run [46014939322](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46014939322) | 41 / 5 (46 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 33/33; ramos 4/4 | lint 0 erros; formatação: 48 arquivos já formatados | CC média A (2,2) em 5 blocos; maior: `_read` A (3); 0 avisos C; 0 falhas. MI: todos os 7 módulos A (menor: `config.py` 88,24) | 1 aviso de depreciação do Starlette (ver abaixo). Duração do pytest: 1,43 s |
| 30/11/2026 | M2 / PR #48 (#5 parte 1), run [46532456119](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46532456119) | 208 / 85 (293 passaram, 0 falharam, 0 ignorados) | 100% total; linhas 463/463; ramos 80/80 | lint 0 erros; formatação OK | CC média A (2,20) em 80 blocos; maior B (10); 0 avisos C; 0 falhas. MI: 22 módulos, todos A | Domínio do cardápio |

Prova de que a CI falha: run [46015179174](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46015179174), com um teste propositalmente quebrado (commit 06e588f, revertido em 044fba8). A etapa de testes falhou (1 falha, 46 passaram) e as demais etapas rodaram mesmo assim; o job terminou vermelho. O run seguinte, [46015286528](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46015286528), voltou a verde.

Versões resolvidas na CI em 27/11 e iguais em 29/11 (artefato `pip-freeze.txt`): Python 3.12.16, fastapi 0.165.0, starlette 1.10.0, pydantic 2.14.4, pydantic_core 2.50.5, uvicorn 0.54.0, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.17.5, httpx 0.29.0, ruff 0.17.6, radon 6.0.1.

## Code smells e dívida técnica
| Data | Local | Problema | Ação | Issue |
|---|---|---|---|---|
| 27/11/2026 | testes de integração (`fastapi.testclient`) | `StarletteDeprecationWarning`: o Starlette 1.10 pede `httpx2` em vez de `httpx` no `TestClient`. Não falha hoje; uma versão futura do Starlette pode quebrar os testes de integração | Avaliar a troca para `httpx2` | [#30](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/30) |

## Critérios de teste funcional (caixa-preta)
Partições de equivalência, valores-limite e transições de estado por regra, rastreados em [rastreabilidade](rastreabilidade.md). Exemplos previstos no [plano](plano-de-projeto.md#testes-e-rastreabilidade). Na #2: partições de configuração (variável ausente, válida, vazia, só espaços). Na #18: partições e limites de dinheiro (0; 0,5; 49,99; 999.999.999.999,99 aceito e 10¹² recusado; 10,505; negativos; tipos errados; NaN e infinito) e uma linha de teste por código do ADR 0003.

## Conclusão
Preencher na entrega final: cobertura obtida, resultado da análise estática, principais smells corrigidos e limitações conhecidas.
