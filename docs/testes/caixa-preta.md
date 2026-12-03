# Critérios de teste funcional (caixa-preta)

Issue: [#20](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/20) "[P20] Consolidar testes de caixa-preta e relatório de qualidade". O PDF pede testes "de acordo com critérios de teste funcional ou caixa-preta". Para cada regra: partições de equivalência (classes válidas e inválidas), valores-limite e transições de estado, com o nome do teste que cobre cada uma. Os testes estão em `tests/unit/` (regras no domínio) e `tests/integration/` (pela API, com banco SQLite temporário e relógio falso).

Atualizado em 03/12/2026. Com o código completo (as 21 branches da fila B juntas): 674 testes (397 unitários, 277 de integração), 100% de cobertura de linhas e de ramos.

## RN01 — Crédito
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Partição válida | 0,50; 1; 2; 5; 10; 20 | aceito, soma ao saldo | `test_accepted_denominations`, `test_post_credito_accumulates` |
| Partição inválida (domínio) | 0,01; 0,25; 0,49; 0,51; 3,00; 50,00; 0; −0,50 | 400 `DADOS_INVALIDOS`, saldo igual | `test_rejected_denominations`, `test_post_credito_denomination_error` |
| Partição inválida (formato) | texto, negativo, 3 casas, ausente | 400 com `detalhes` | `test_post_credito_validation_errors` |
| Limite do saldo | 49,50 + 0,50 = 50,00 | aceito | `test_credit_limit_boundaries`, `test_post_credito_limit_error` |
| Limite do saldo | 50,00 + 0,50; 49,99 + 0,50; 31,00 + 20 | 400 `LIMITE_CREDITO_EXCEDIDO`, recusa inteira | idem |
| Estado | PREPARANDO; MANUTENCAO; AGUARDANDO_LIMPEZA | 409; 503; 503 (D-4a) | `test_credit_rejected_outside_pronta`, `test_post_credito_state_errors` |
| Ordem | denominação → estado → limite | primeira falha vence | `test_credit_check_order` |

## RN02 e RN03 — Pedido, cobrança e consumo
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Caminho do PDF | R$ 10, cappuccino, 2 açúcares | 201; crédito 3,50; estoque −40/−8/−100/−5/−10/−1 | `test_accept_order_pdf_example`, `test_create_order_pdf_example` |
| Açúcar | 0 e 3 válidos; −1, 4, `"2"`, ausente | 400 com `detalhes` | `test_create_order_validation_errors`, `test_consumption_rejects_sugar_outside_0_to_3` |
| Bebida | 1 a 5 válidas; 0, 6, 9 | 404 `PRODUTO_NAO_ENCONTRADO` | `test_get_recipe_unknown_id_raises`, `test_create_order_domain_errors` |
| Limite do crédito | crédito = preço; preço − 0,01 | aceito, saldo 0; 402 com a mensagem do PDF | `test_accept_order_credit_boundary` |
| Limite do estoque | quantidade exata de cada item (com 15 g de açúcar e 1 copo); uma unidade a menos | aceito; 409 `ESTOQUE_INSUFICIENTE` | `test_accept_order_stock_boundaries`, `test_create_order_without_stock` |
| Itens não usados | expresso sem açúcar | só água, café e copo mudam | `test_create_order_debits_only_recipe_items` |
| Ordem | estado → crédito → estoque | primeira falha vence | `test_accept_order_check_order` |
| Atomicidade | falha ao gravar o pedido | nada gravado | `test_order_rollback_on_midway_failure` |
| Concorrência | dois pedidos simultâneos, conexões independentes, 20 rodadas | um 201, outro 409 | `test_order_atomicity_and_concurrency` |
| Preço cobrado | preço alterado depois | pedido mantém o valor | `test_order_keeps_charged_price` |

## RN04 — Preparo
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Limite do tempo | previsão − 1 s; previsão exata | EM_PREPARO; CONCLUIDO | `test_update_before_deadline_keeps_preparing`, `test_update_at_deadline_concludes`, `test_get_order_status_follows_clock` |
| Arredondamento | aceite com fração de segundo | previsão arredondada para cima | `test_order_times_are_whole_seconds` |
| Idempotência | várias consultas; reinício | contador +1 uma vez | `test_update_is_idempotent`, `test_repeated_reads_count_completion_once`, `test_restart_after_deadline_concludes_once` |
| Sem consulta antes | pedido novo depois da previsão | aceito | `test_new_order_after_deadline_is_accepted` |

## RN05 — Cancelamento
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Partição válida | EM_PREPARO | 200; preço volta; estoque não | `test_cancel_refunds_price_without_restoring_stock` |
| Partição inválida | CONCLUIDO; CANCELADO; inexistente; `abc` | 409; 409; 404; 400 | `test_cancel_twice_refunds_once`, `test_cancel_after_completion_changes_nothing`, `test_cancel_unknown_order` |
| Limite do tempo | previsão − 1 s; previsão exata | aceito; 409 | `test_cancel_race_with_completion` |
| Limite do saldo | R$ 50,00 − 6,50 + 6,50 | volta a 50,00 | `test_refund_never_exceeds_limit` |

## RN06 — Troco
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Estados | os quatro | 200, crédito zerado | `test_devolver_troco_in_any_state`, `test_change_all_states` |
| Limite | crédito 0 | 200, devolve 0,00 | `test_change_with_zero_credit` |
| Concorrência | dois pedidos de troco simultâneos | soma devolvida = saldo | `test_change_concurrent_requests_return_credit_once` |

## RN07 e RN08 — Limpeza e manutenção (transições de estado)
Tabela de transições: os 7 pares válidos e os 17 inválidos de estado × evento são testados, com e sem limpeza pendente (`test_transition_table`, `test_invalid_transitions_raise`).

| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Limite do contador | 29ª conclusão; 30ª | PRONTA; AGUARDANDO_LIMPEZA | `test_estado_apos_conclusao_requires_cleaning_at_30`, `test_29th_completion_returns_to_pronta` |
| Ciclo completo | 30ª → manutenção → limpeza → saída | PRONTA, pedido aceito | `test_cleaning_cycle` |
| Entrada | PRONTA, AGUARDANDO_LIMPEZA; PREPARANDO, MANUTENCAO | 200; 409 | `test_enter_maintenance_from_allowed_states`, `test_enter_maintenance_rejected` |
| Saída | contador 29; 30 | PRONTA; AGUARDANDO_LIMPEZA | `test_exit_maintenance_preserves_pending_cleaning`, `test_exit_without_cleaning_keeps_pending` |
| Limpeza fora de manutenção | PRONTA | 409, contador igual | `test_cleaning_errors` |

## RN09 — Reabastecimento
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Limite | atual + quantidade = capacidade; +1 | aceito; 422, sem reposição parcial | `test_refill_capacity_boundaries`, `test_refill_endpoint_errors` |
| Estado | MANUTENCAO; os outros três | aceito; 409 | `test_refill_rejected_outside_maintenance` |
| Entrada | item inexistente; 0; −1; 1,5; ausente | 400 | `test_refill_validation_errors` |

## RN10 — Cardápio e preço
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Disponibilidade | quantidade exata de cada ingrediente; uma a menos; 0 copo; açúcar 0 | D-Q3 | `test_availability_ingredient_boundaries`, `test_availability_zero_cups_makes_all_unavailable`, `test_availability_ignores_sugar_stock` |
| Independência | MANUTENCAO, crédito 0 | disponibilidade igual | `test_menu_availability_ignores_state_and_credit` |
| Preço | > 0 (0,01; 6,75); 0; −1; 3 casas | 200; 400 | `test_validar_preco`, `test_price_update_validation_errors` |

## RN11 — Acesso do operador
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Token | ausente; inválido; outro algoritmo; outro segredo; sem `sub`; expirado (3600 s); válido até 3599 s | 401; 200 | `test_verify_rejects_invalid_tokens`, `test_verify_returns_operator_until_expiry`, `test_protected_route_accepts_token_until_it_expires` |
| Credenciais | certas; senha errada; usuário errado; vazias; maiúscula diferente | 200; 401 | `test_login_rejects_wrong_credentials`, `test_login_with_wrong_credentials_returns_401` |
| Rotas | cada rota `/operador/*` sem token | 401 | `test_stock_requires_token`, `test_maintenance_requires_token`, `test_report_requires_token`, `test_cleaning_errors` |

## RN12 — Relatório
| Critério | Classe ou valor | Esperado | Teste |
|---|---|---|---|
| Status | CONCLUIDO; EM_PREPARO; CANCELADO | só o primeiro conta | `test_report_counts_only_concluded_by_charged_price`, `test_sales_report_period_and_cancellations` |
| Limites | conclusão em `from`; em `to`; 1 s fora | inclusivos | `test_report_period_is_inclusive`, `test_report_period_limits_are_inclusive` |
| Fuso | sem fuso; `Z`; `+00:00`; `-03:00` | mesmo período | `test_parse_instant_accepted_formats`, `test_report_period_timezones` |
| Entrada inválida | data sem hora; data inexistente; ausente; `from` > `to` | 400 | `test_parse_instant_rejects_invalid`, `test_report_invalid_input`, `test_report_rejects_inverted_period` |

## Persistência (ENG-PERSIST)
| Critério | Situação | Esperado | Teste |
|---|---|---|---|
| Primeira subida | banco novo | PRONTA, crédito 0, seis reservatórios cheios | `test_initial_state_full_stock`, `test_app_lifespan_initializes_database` |
| Reinício | depois de operações; durante o preparo; depois da previsão | nada perdido; EM_PREPARO; conclui uma vez | `test_restart_recovery`, `test_restart_during_preparation_keeps_order_preparing`, `test_restart_after_deadline_concludes_once` |
| Falha e reinício | falha ao gravar o pedido | nada gravado | `test_failed_order_then_restart_leaves_nothing` |
