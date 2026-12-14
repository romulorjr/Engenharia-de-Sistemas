# Tarefas — [P06] Consultar estoque e alertas (#6)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: implementada com a spec em 30/11/2026, no mesmo PR. Revisada no [PR #67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67) e mesclada em `main` pelo [PR #73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) (09/12/2026).

- [x] 1. `LIMIARES_ALERTA` e `nivel_baixo` em `domain/stock.py`; `tests/unit/test_stock_alerts.py`. _Requisito 2_
- [x] 2. `services/stock.py` e `GET /operador/estoque`; `tests/integration/test_stock_api.py`. _Requisitos 1, 3, 4_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
