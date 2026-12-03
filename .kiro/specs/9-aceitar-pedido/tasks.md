# Tarefas — [P09] Aceitar pedido e debitar atomicamente (#9)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec e ADR 0008 aprovados (PR #42, 30/11/2026).

- [x] 1. `domain/state.py` e `tests/unit/test_state.py`; ADR 0008 aceito. _Requisito 4_
- [x] 2. `domain/order.py` e `tests/unit/test_order.py`. _Requisitos 1.3–1.6, 2.1, 3.2_
- [x] 3. Migração `0003_order_table`, `persistence/orders.py`, atributo `pedidos` na unidade de trabalho; `tests/integration/test_orders.py`. _Requisito 2.5, 3.1_
- [x] 4. `services/orders.py` e `api/routes/orders.py`; `tests/integration/test_orders_api.py`. _Requisitos 1, 2, 5_
- [ ] 5. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade; avisar #36 que pode começar.
