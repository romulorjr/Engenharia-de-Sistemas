# Requisitos — [P13] Entrar e sair da manutenção (#13)

Issue: [#13](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/13). Requisito de rastreabilidade: RN08 (e a parte de RN07 que diz respeito à saída: limpeza pendente). Milestone: M3 – Operador e manutenção. Decisões aplicáveis: D-4f (409 `ESTADO_INVALIDO` para o operador no estado errado), D-4d e [ADR 0004](../../../docs/adr/0004-autenticacao-operador-jwt.md) (token), [ADR 0003](../../../docs/adr/0003-modelo-de-erros.md) item 5, [ADR 0008](../../../docs/adr/0008-controle-de-estados.md), re-escopo [#37](https://github.com/romulorjr/Engenharia-de-Sistemas/issues/37) (a [P15] usa `limpeza_pendente` desta issue). Contratos: publica C-14; consome C-01, C-03, C-04, C-05, C-06, C-07, C-10.

Status: **rascunho para aprovação** (30/11/2026). Nenhum código.

## Introdução
O operador coloca a máquina em manutenção para reabastecer ([P14]) ou limpar ([P15]) e depois a devolve ao uso. Pelo PDF, só se entra em manutenção com a máquina PRONTA ou AGUARDANDO_LIMPEZA, e ao sair a máquina volta a PRONTA, ou a AGUARDANDO_LIMPEZA se a limpeza ainda estiver pendente.

## Glossário
- **Limpeza pendente:** 30 ou mais preparos concluídos desde a última limpeza (`preparos_desde_limpeza >= 30`). Derivada do contador, sem coluna própria (nota da spec da #4).

## Requisito 1 — Entrar (RN08)
Critérios de aceite:
1. QUANDO o operador pedir para entrar com a máquina PRONTA ou AGUARDANDO_LIMPEZA, O SISTEMA DEVE passar a máquina a MANUTENCAO.
2. SE a máquina estiver PREPARANDO ou já em MANUTENCAO, ENTÃO 409 `ESTADO_INVALIDO` e o estado NÃO DEVE mudar.
3. Um preparo vencido DEVE ser concluído antes da decisão (`atualizar_preparo`): depois da previsão, a entrada é aceita.

## Requisito 2 — Sair (RN08, RN07)
Critérios de aceite:
1. QUANDO o operador pedir para sair com a máquina em MANUTENCAO, O SISTEMA DEVE passar a máquina a PRONTA SE não houver limpeza pendente, ou a AGUARDANDO_LIMPEZA SE houver.
2. SE a máquina não estiver em MANUTENCAO, ENTÃO 409 `ESTADO_INVALIDO` e o estado NÃO DEVE mudar.
3. Crédito, estoque e contador NÃO DEVEM mudar ao entrar ou sair.

## Requisito 3 — Acesso (RN11)
Critérios de aceite:
1. A rota DEVE exigir o token do operador; sem token válido, 401 `NAO_AUTORIZADO`.
2. O corpo DEVE ter `acao` com `ENTRAR` ou `SAIR`; outro valor, tipo errado ou ausência: 400 `DADOS_INVALIDOS` com `detalhes`.

## Requisito 4 — Resposta e documentação
Critérios de aceite:
1. 200 com `estado` depois da transição.
2. A rota DEVE estar no OpenAPI com segurança `bearerAuth` e as respostas 200, 400, 401 e 409.

## Fora do escopo
Registrar a limpeza e a 30ª conclusão ([P15]); reabastecer ([P14]); bloqueio de crédito e pedidos em MANUTENCAO, que já vem de [P07] e [P09] via `exigir_pronta`.
