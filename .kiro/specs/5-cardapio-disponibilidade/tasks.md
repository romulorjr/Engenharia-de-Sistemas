# Tarefas — [P05] Implementar cardápio e disponibilidade (#5)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: spec em rascunho (30/11/2026); implementação depois da aprovação.

- [ ] 1. `domain/catalog.py` e `tests/unit/test_catalog.py` (sete testes unitários). _Requisitos 1, 3_
- [ ] 2. Migração `0002_price_table`, `persistence/prices.py`, atributo `precos` na unidade de trabalho; `tests/integration/test_prices.py`. _Requisito 2_
- [ ] 3. `services/catalog.py` e `api/routes/products.py`; `tests/integration/test_menu_api.py`. _Requisito 4_
- [ ] 4. CI verde; README (rota implementada), `docs/api/openapi.yaml` (`x-status: implemented`), CHANGELOG, CONTEXT, matriz, relatório de qualidade.
