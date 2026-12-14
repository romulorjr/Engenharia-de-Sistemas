# Tarefas — [P11] Cancelar pedido sem repor ingredientes (#11)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec aprovada (PR #42, 30/11/2026). Revisada no [PR #65](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/65) e mesclada em `main` pelo [PR #73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) (09/12/2026).

- [x] 1. `cancelar_pedido` em `domain/order.py`; `tests/unit/test_order_cancel.py`. _Requisitos 1.1–1.3, 2.1_
- [x] 2. `PedidoService.cancelar` e `POST /pedidos/{id}/cancelar`; `tests/integration/test_cancel_api.py`. _Requisitos 1, 2, 3_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
