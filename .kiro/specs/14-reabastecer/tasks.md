# Tarefas — [P14] Reabastecer reservatórios (#14)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026), revisada junto com a parte 1. Em `main`: [PR #51](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/51) (30/11/2026) e [PR #74](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/74) (09/12/2026).

- [x] 1. `domain/refill.py` e `tests/unit/test_refill.py`. _Requisitos 1.1, 1.2, 2.1–2.3, 3.1_
- [x] 2. `EstoqueService.reabastecer` e `POST /operador/estoque/reabastecer` (depois da [P06] e da [P13]); `tests/integration/test_refill_api.py`. _Requisitos 1.3, 3.2, 4_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
