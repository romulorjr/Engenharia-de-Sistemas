# Tarefas — [P05] Implementar cardápio e disponibilidade (#5)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec aprovada (PR #42, 30/11/2026). Em `main`: [PR #48](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/48) (30/11/2026) e [PR #58](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/58) (03/12/2026).

- [x] 1. `domain/catalog.py` e `tests/unit/test_catalog.py` (sete testes unitários). _Requisitos 1, 3_
- [x] 2. Migração `0002_price_table`, `persistence/prices.py`, atributo `precos` na unidade de trabalho; `tests/integration/test_prices.py`. _Requisito 2_
- [x] 3. `services/catalog.py` e `api/routes/products.py`; `tests/integration/test_menu_api.py`. _Requisito 4_
- [x] 4. CI verde; README (rota implementada), `docs/api/openapi.yaml` (`x-status: implemented`), CHANGELOG, CONTEXT, matriz, relatório de qualidade.
