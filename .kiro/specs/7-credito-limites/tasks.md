# Tarefas — [P07] Inserir crédito e validar limites (#7)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec aprovada (PR #42, 30/11/2026). Em `main`: [PR #49](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/49) (30/11/2026) e [PR #59](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/59) (04/12/2026).

- [x] 1. `domain/guards.py`, `domain/credit.py`; `tests/unit/test_guards.py`, `tests/unit/test_credit.py`. _Requisitos 1–3_
- [x] 2. `services/preparation.py` (esboço de `atualizar_preparo`) e `services/credit.py`. _Requisitos 2.3, 4_
- [x] 3. `api/routes/credit.py` (`POST /credito`, `GET /status`); `tests/integration/test_credit_api.py`. _Requisitos 1.2, 4, 5, 6_
- [x] 4. CI verde; README (rotas implementadas, códigos de erro), `docs/api/openapi.yaml` (`x-status: implemented`), CHANGELOG, CONTEXT, matriz, relatório de qualidade.
