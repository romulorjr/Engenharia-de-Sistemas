# Tarefas — #4 Criar banco, migrações e inicialização idempotente

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: **spec aprovada em 29/11/2026; implementação depois da #18 e da confirmação da proteção de `main` (#27) pelo responsável.** Nenhuma tarefa iniciada.

Implementação no PR #32, junto com a [#18](../18-contrato-erros/tasks.md), depois dela, em commits separados com `Refs #4`.

- [ ] 1. Domínio da máquina e do estoque
  - `domain/machine.py` e `domain/stock.py`.
  - Testes `test_stock_capacities_match_pdf`, `test_initial_machine` (executáveis no ambiente do agente).
  - _Requisitos: 3.1_

- [ ] 2. Dependências e conexão
  - SQLAlchemy e Alembic com `==` no `pyproject.toml`; `package-data` para `script.py.mako`.
  - `persistence/database.py` com os eventos `connect` e `begin`.
  - _Requisitos: 1.1, 1.2, 2.5, 4.4_

- [ ] 3. Modelos, migração inicial e Alembic
  - `persistence/models.py`; `migrations/env.py`, `script.py.mako`, `versions/0001_initial_schema.py` (tabelas, carga e `downgrade`); `alembic.ini`.
  - Testes `test_database_constraints`, `test_migration_seed_matches_domain_capacities`, `test_migrations_downgrade_and_upgrade`, `test_alembic_cli_uses_settings`.
  - _Requisitos: 2.1, 2.3, 2.4, 5.1, 5.2_

- [ ] 4. Repositories e unidade de trabalho
  - `services/unit_of_work.py` (interfaces), `persistence/repositories.py`, `persistence/unit_of_work.py`.
  - Testes `test_unit_of_work_commits_on_success`, `test_unit_of_work_rolls_back_on_error`, `test_write_transaction_takes_lock_at_begin`, `test_concurrent_increments_are_not_lost`.
  - _Requisitos: 4.1–4.5_

- [ ] 5. Inicialização e integração com a aplicação
  - `persistence/initialization.py`; `lifespan` e `app.state.unit_of_work_factory` em `create_app`.
  - `Settings.web_concurrency` e aviso na subida (ADR 0001, adendo de 29/11).
  - Testes `test_initial_state_full_stock`, `test_initialization_idempotent`, `test_restart_preserves_state`, `test_concurrent_initialization`, `test_app_lifespan_initializes_database`, `test_app_fails_when_database_cannot_open`, `test_settings_reads_web_concurrency`, `test_startup_warns_when_web_concurrency_above_one`.
  - _Requisitos: 1.3, 2.2, 2.6, 3.1–3.4_

- [ ] 6. CI
  - Teste de fumaça com banco em pasta temporária; etapa que gera o wheel e confere as migrações.
  - Run verde; ler log e artefatos; registrar números e avisos do Radon.
  - _Requisitos: 2.5, 6.1_

- [ ] 7. Documentação
  - README (variável de banco, onde o arquivo é criado, `alembic upgrade head`, como criar migração, um único processo); `docs/arquitetura.md` (persistência implementada); CHANGELOG; CONTEXT; `docs/rastreabilidade.md` (ENG-PERSIST → arquivos e testes reais); `docs/quality-report.md`; `docs/contributions.md`.
  - _Requisitos: 6.2_
