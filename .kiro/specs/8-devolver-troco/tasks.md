# Tarefas — [P08] Devolver troco (#8)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: implementada com a spec em 30/11/2026, no mesmo PR. Em `main` pelo [PR #60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60) (07/12/2026).

- [x] 1. `devolver_troco` em `domain/credit.py`; `test_devolver_troco_in_any_state`. _Requisitos 1.1, 1.2_
- [x] 2. `CreditoService.devolver_troco` e `POST /troco`; `tests/integration/test_change_api.py`. _Requisitos 1, 2, 3_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
