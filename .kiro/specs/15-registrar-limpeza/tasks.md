# Tarefas — [P15] Registrar limpeza obrigatória (#15)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: implementada com a spec em 30/11/2026, no mesmo PR.

- [x] 1. `limpeza_pendente` em `domain/machine.py`; corpo novo de `estado_apos_conclusao`; `registrar_limpeza`; testes unitários. _Requisitos 1, 2.1, 2.2_
- [x] 2. `ManutencaoService.registrar_limpeza` e `POST /operador/limpeza`; `tests/integration/test_cleaning_api.py`. _Requisitos 2, 3_
- [ ] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade.
