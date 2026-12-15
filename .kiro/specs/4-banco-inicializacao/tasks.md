# Tarefas — #4 Criar banco, migrações e inicialização idempotente

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec aprovada em 29/11/2026. Implementação em quatro PRs ([desvios](design.md#desvios-da-implementação-30112026)), todos em `main`: parte 1 ([PR #41](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/41)), parte 2 ([PR #45](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/45)) e parte 3a ([PR #54](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/54)) em 30/11/2026; parte 3b ([PR #55](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/55)) em 01/12/2026.

## Parte 1 — `feature/banco-esquema-inicializacao`
- [x] 1. Domínio da máquina e do estoque
  - `domain/machine.py` e `domain/stock.py`; testes `test_stock_capacities_match_pdf`, `test_initial_machine`.
  - _Requisitos: 3.1_
- [x] 2. Dependências e conexão
  - `sqlalchemy==2.1.9` e `alembic==1.20.1`; `persistence/database.py` com os eventos `connect` e `begin`.
  - Testes `test_write_transaction_takes_lock_at_begin` (corrigido), `test_connection_enables_foreign_keys_and_lock_timeout`.
  - _Requisitos: 1.1, 1.2, 4.4_
- [x] 3. Migração inicial e inicialização
  - `migrations/env.py` (só conexão compartilhada), `versions/0001_initial_schema.py` (tabelas, carga e `downgrade`), `persistence/initialization.py`.
  - Testes `test_initial_state_full_stock`, `test_initialization_idempotent`, `test_restart_preserves_state`, `test_database_constraints`, `test_migration_seed_matches_domain_capacities`, `test_migrations_downgrade_and_upgrade` e o teste de conexão compartilhada, trocado na parte 2 por `test_alembic_cli_uses_settings`.
  - _Requisitos: 2.1, 2.4, 3.1–3.3, 5.1_
- [x] 4. CI verde (run [46441507430](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46441507430): 243 testes, 100%); números no relatório de qualidade.

## Parte 2 — `feature/banco-migracoes-cli`
Código e testes na branch desde 30/11/2026 (283 linhas pela regra da rodada); PR depois do merge do #41, com a branch atualizada e README (CLI do Alembic, como criar migração).
- [x] 5. CLI do Alembic: `alembic.ini` (formatação da revisão nova pelo Ruff), `database_url_from_env`, `script.py.mako`, ramo da CLI e recusa do modo offline no `env.py`. Testes `test_alembic_cli_uses_settings`, `test_alembic_offline_mode_is_rejected`, `test_database_url_from_env*`. _Requisito 2.3_
- [x] 6. `persistence/models.py` como `target_metadata`; `package-data` e etapa do wheel na CI; apagar do `pyproject.toml` o comentário "SQLAlchemy e Alembic entram na #4", que a parte 1 mantém para não conflitar com o PR #40. _Requisitos 2.5, 5.2_
- [x] 7. `test_concurrent_initialization`, `test_business_limits_are_not_database_constraints`. _Requisitos 3.4, 5.2_

## Parte 3 — dividida em 3a e 3b (30/11/2026, limite de 400 linhas: 480 juntas)
Parte 3a, `feature/banco-unidade-de-trabalho` (295 linhas): tarefa 8. Parte 3b, `feature/banco-inicializacao-app` (185 linhas): tarefa 9, depois da [P12] parte 2 (`api/dependencies.py`).
- [x] 8. `services/unit_of_work.py` (interfaces), `persistence/repositories.py`, `persistence/unit_of_work.py`. `persistence/runtime.py` (`Database`). Testes `test_unit_of_work_commits_on_success`, `test_unit_of_work_rolls_back_on_error`, `test_concurrent_increments_are_not_lost`, `test_repositories_return_domain_objects`, `test_sqlalchemy_unit_of_work_matches_the_service_interface`, `test_unit_of_work_cannot_be_entered_twice`, `test_repositories_report_missing_seed`. _Requisitos 4.1–4.5_
- [x] 9. `lifespan` e `app.state.unit_of_work_factory` em `create_app`; erro de banco indisponível com a URL; `Settings.web_concurrency` e aviso. Testes `test_app_lifespan_initializes_database`, `test_app_fails_when_database_cannot_open`, `test_settings_reads_web_concurrency`, `test_startup_warns_when_web_concurrency_above_one`. Fumaça com banco em pasta temporária. _Requisitos 1.3, 2.2, 2.6_
- [x] 10. Documentação final: README (onde o arquivo é criado, `alembic upgrade head`, como criar migração), arquitetura, CHANGELOG, CONTEXT, matriz, relatório de qualidade, contribuições. _Requisito 6.2_
