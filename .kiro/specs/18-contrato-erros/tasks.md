# Tarefas — #18 Padronizar validação e erros da API

Requisitos: [requirements.md](requirements.md). Design: [design.md](design.md). Status: **aguardando aprovação da spec e confirmação da proteção de `main` (#27)**; nenhuma tarefa iniciada.

Implementação no mesmo PR da [#4](../4-banco-inicializacao/tasks.md), em commits separados com `Refs #18`. Ordem proposta: #18 primeiro (não acrescenta dependências), depois #4.

- [ ] 1. Exceções de domínio e formatação de mensagens
  - `domain/errors.py` com `DomainError` e as subclasses da tabela do design; `domain/money.py` com `format_brl`.
  - Testes `test_default_messages`, `test_saldo_insuficiente_message_matches_pdf`, `test_format_brl` (executáveis no ambiente do agente: só biblioteca padrão).
  - _Requisitos: 3.1, 3.2, 3.3_

- [ ] 2. Tipo `Reais` para dinheiro na entrada
  - `api/money.py` com `cents_from_reais` e o tipo anotado.
  - Testes `test_cents_from_reais_*`.
  - _Requisitos: 5.1, 5.2, 5.4_

- [ ] 3. Saída monetária com duas casas
  - Conforme a opção aprovada (B ou A); `MoneyJSONResponse` como resposta padrão em `create_app`.
  - Se B: ADR 0007 antes do código.
  - Teste `test_money_rendered_with_two_decimals` (e `test_openapi_numbers_are_money` se B).
  - _Requisitos: 5.3_

- [ ] 4. Mapeamento e handlers
  - `api/errors.py` com `Erro`, `ERROR_MAP`, `register_error_handlers`, `error_responses`; registro em `create_app`.
  - Testes `test_error_contract`, `test_every_domain_error_is_mapped`, `test_validation_errors_return_400`, `test_rejected_request_does_not_call_service`, `test_framework_errors_use_envelope`, `test_money_api_input`.
  - _Requisitos: 1.1–1.3, 2.1–2.3, 4.1–4.3_

- [ ] 5. OpenAPI
  - `api/openapi.py`; registro em `create_app`.
  - Teste `test_openapi_error_contract`.
  - _Requisitos: 6.1, 6.2, 6.3_

- [ ] 6. Verificar na CI
  - Run verde; ler log e artefatos; registrar números e avisos do Radon.
  - _Requisitos: todos_

- [ ] 7. Documentação
  - README (Códigos de erro, com os códigos novos se aprovados); adendo ao ADR 0003; ADR 0007 se B; CHANGELOG; CONTEXT; `docs/rastreabilidade.md` (ENG-API → arquivos e testes reais); `docs/quality-report.md`; `docs/contributions.md`; `docs/arquitetura.md` (componentes de erro e dinheiro); `docs/api/openapi.yaml` continua até a #21.
  - _Requisitos: 7.1_
