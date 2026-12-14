# Tarefas — [P13] Entrar e sair da manutenção (#13)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec aprovada (PR #42, 30/11/2026). Revisada no [PR #66](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/66) e mesclada em `main` pelo [PR #73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) (09/12/2026).

- [x] 1. `domain/maintenance.py`; `tests/unit/test_maintenance.py`. _Requisitos 1, 2_
- [x] 2. `services/maintenance.py` e `api/routes/maintenance.py`; `tests/integration/test_maintenance_api.py`. _Requisitos 1–4_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
