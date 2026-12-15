# Tarefas — [P10] Concluir preparo e controlar estados (#10)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec aprovada (PR #42, 30/11/2026). Revisada no [PR #64](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/64) e mesclada em `main` pelo [PR #73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73) (09/12/2026).

- [x] 1. Fixture `memory_uow` em `tests/unit/conftest.py`; corpo de `atualizar_preparo`; `tests/unit/test_preparation.py`. _Requisitos 1, 2.1_
- [x] 2. `PedidoService.consultar` e `GET /pedidos/{id}`; `tests/integration/test_preparation_api.py`. _Requisitos 2–4_
- [x] 3. Conferir que `GET /status`, `POST /credito` e `POST /pedidos` chamam `atualizar_preparo` primeiro. _Requisito 3.1_
- [x] 4. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
