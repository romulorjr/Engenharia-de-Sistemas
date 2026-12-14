# Tarefas — [P15] Registrar limpeza obrigatória (#15)

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: implementada com a spec em 30/11/2026, no mesmo PR. Em `main` pelo [PR #75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75) (09/12/2026).

- [x] 1. `limpeza_pendente` em `domain/machine.py`; corpo novo de `estado_apos_conclusao`; `registrar_limpeza`; testes unitários. _Requisitos 1, 2.1, 2.2_
- [x] 2. `ManutencaoService.registrar_limpeza` e `POST /operador/limpeza`; `tests/integration/test_cleaning_api.py`. _Requisitos 2, 3_
- [x] 3. CI verde; README, `docs/api/openapi.yaml`, CHANGELOG, CONTEXT, matriz, relatório de qualidade. Evidência em `main`: CI verde no PR e no push em `main`; README e `docs/api/openapi.yaml` (`x-status: implemented`) com a rota; CHANGELOG, CONTEXT e matriz citam a issue; o relatório de qualidade cobre este código na medição final, sem linha própria por PR.
