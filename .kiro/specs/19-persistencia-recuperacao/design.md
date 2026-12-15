# Design — [P19] Validar persistência e recuperação (#19)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado e mesclado em `main` com os testes ([PR #79](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/79)).

Cada teste usa a API completa: uma aplicação, depois outra criada com `create_app` sobre o mesmo arquivo SQLite, com o mesmo relógio falso. A segunda aplicação aplica as migrações (nada a aplicar) e lê o banco.

## Testes
| Teste | Arquivo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|
| `test_restart_recovery` | `tests/integration/test_restart_recovery.py` | depois de crédito, pedido concluído, troca de preço e manutenção, a aplicação nova mostra o mesmo status, estoque, preço e pedido | 1.1 |
| `test_restart_during_preparation_keeps_order_preparing` | `tests/integration/test_restart_recovery.py` | reinício em +5 s: pedido EM_PREPARO, status PREPARANDO, pedido novo 409 | 2.1 |
| `test_restart_after_deadline_concludes_once` | `tests/integration/test_restart_recovery.py` | reinício em +30 s: CONCLUIDO, contador 1, estoque descontado uma vez, mesmo depois de várias consultas e de um segundo reinício | 2.2 |
| `test_cancel_after_restart_refunds_once` | `tests/integration/test_restart_recovery.py` | reinício em +5 s e cancelamento: crédito de volta uma vez; segundo cancelamento 409 | 2.3 |
| `test_failed_order_then_restart_leaves_nothing` | `tests/integration/test_restart_recovery.py` | falha provocada ao gravar o pedido; aplicação nova: sem pedido, crédito e estoque iguais aos de antes | 3.1 |
