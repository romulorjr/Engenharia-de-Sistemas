# Tarefas — #18 Padronizar validação e erros da API

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: **implementada em 29/11/2026** no PR #32; CI verde no run [46300398169](https://github.com/romulorjr/Engenharia-de-Sistemas/actions/runs/46300398169). PR #32 mesclado em `main` em 30/11/2026.

Implementação no PR #32, junto com a [#4](../4-banco-inicializacao/tasks.md), em commits separados com `Refs #18`. Ordem: #18 primeiro (não acrescenta dependências), depois #4.

- [x] 0. Decisões registradas antes do código (29/11/2026)
  - ADR 0007 (saída monetária); ponteiro no ADR 0005; adendo ao ADR 0003 (405, 500, `detalhes`); `motivo` no `enum` de `docs/api/openapi.yaml`.

- [x] 1. Exceções de domínio e formatação de mensagens
  - `domain/errors.py` com `DomainError` e as doze subclasses do design; `domain/money.py` com `format_brl`.
  - Testes `test_default_messages`, `test_saldo_insuficiente_message_matches_pdf`, `test_format_brl` (executáveis no ambiente do agente: só biblioteca padrão).
  - _Requisitos: 3.1, 3.2, 3.3_

- [x] 2. Tipo `Reais`
  - `api/money.py` com `cents_from_reais`, `reais_from_cents` e os tipos `ReaisEntrada` e `ReaisSaida` (desvio: dois tipos em vez de um; ver design).
  - Testes `test_cents_from_reais_*`, `test_reais_from_cents_*`.
  - _Requisitos: 5.1, 5.2, 5.5_

- [x] 3. Saída monetária com duas casas (ADR 0007)
  - `api/responses.py` com `MoneyJSONResponse`; resposta padrão em `create_app`.
  - Testes `test_encode_json_writes_floats_with_two_decimals_everywhere`, `test_money_response_render_is_utf8_json`, `test_encode_json_rejects_non_finite_floats`, `test_money_rendered_with_two_decimals`, `test_openapi_numbers_are_money`.
  - _Requisitos: 5.3, 5.4_

- [x] 4. Mapeamento, validação e handlers
  - `api/errors.py` com `Motivo`, `DetalheErro`, `Erro`, `ERROR_MAP`, `register_error_handlers`, `error_responses`; registro em `create_app`.
  - Testes `test_error_contract`, `test_every_domain_error_is_mapped`, `test_validation_errors_return_400`, `test_validation_detalhes_structure`, `test_rejected_request_does_not_call_service`, `test_framework_errors_use_envelope`, `test_internal_error_hides_details_and_logs`, `test_money_api_input_accepted`, `test_money_api_input_rejected`.
  - _Requisitos: 1.1–1.3, 2.1–2.4, 4.1–4.3_

- [x] 5. OpenAPI
  - `api/openapi.py`; registro em `create_app`.
  - Teste `test_openapi_error_contract`.
  - _Requisitos: 6.1–6.4_

- [x] 6. Verificar na CI
  - Run verde; ler log e artefatos; registrar números e avisos do Radon.
  - _Requisitos: todos_

- [x] 7. Documentação
  - README (Códigos de erro); CHANGELOG; CONTEXT; `docs/rastreabilidade.md` (ENG-API → arquivos e testes reais); `docs/quality-report.md`; `docs/contributions.md`; `docs/arquitetura.md` (componentes de erro e dinheiro); `docs/api/openapi.yaml` continua até a #21.
  - _Requisitos: 7.1_
