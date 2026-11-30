# Tarefas — [P11] Cancelar pedido sem repor ingredientes (#11)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026); implementação depois da aprovação e do PR da [P10] aberto.

- [ ] 1. `cancelar_pedido` em `domain/order.py`; `tests/unit/test_order_cancel.py`. _Requisitos 1.1–1.3, 2.1_
- [ ] 2. `PedidoService.cancelar` e `POST /pedidos/{id}/cancelar`; `tests/integration/test_cancel_api.py`. _Requisitos 1, 2, 3_
- [ ] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade.
