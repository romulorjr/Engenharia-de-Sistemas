# Tarefas — [P07] Inserir crédito e validar limites (#7)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026); implementação depois da aprovação.

- [ ] 1. `domain/guards.py`, `domain/credit.py`; `tests/unit/test_guards.py`, `tests/unit/test_credit.py`. _Requisitos 1–3_
- [ ] 2. `services/preparation.py` (esboço de `atualizar_preparo`) e `services/credit.py`. _Requisitos 2.3, 4_
- [ ] 3. `api/routes/credit.py` (`POST /credito`, `GET /status`); `tests/integration/test_credit_api.py`. _Requisitos 1.2, 4, 5, 6_
- [ ] 4. CI verde; README (rotas implementadas, códigos de erro), `docs/api/openapi.yaml` (`x-status: implemented`), CHANGELOG, CONTEXT, matriz, relatório de qualidade.
