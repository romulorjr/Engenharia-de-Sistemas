# Tarefas — [P10] Concluir preparo e controlar estados (#10)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026); implementação depois da aprovação e do PR da [P09] aberto.

- [ ] 1. Fixture `memory_uow` em `tests/unit/conftest.py`; corpo de `atualizar_preparo`; `tests/unit/test_preparation.py`. _Requisitos 1, 2.1_
- [ ] 2. `PedidoService.consultar` e `GET /pedidos/{id}`; `tests/integration/test_preparation_api.py`. _Requisitos 2–4_
- [ ] 3. Conferir que `GET /status`, `POST /credito` e `POST /pedidos` chamam `atualizar_preparo` primeiro. _Requisito 3.1_
- [ ] 4. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade.
