# Tarefas — [P17] Consultar relatório por período (#17)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: implementada com a spec em 30/11/2026, no mesmo PR. Em `main` pelo [PR #77](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/77) (09/12/2026).

- [x] 1. `domain/report.py`, `parse_instant`, `list_concluidos`; testes unitários. _Requisitos 1, 2_
- [x] 2. `RelatorioService` e `GET /operador/relatorio`; `tests/integration/test_report_api.py`. _Requisitos 1.3, 2.5, 3_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
