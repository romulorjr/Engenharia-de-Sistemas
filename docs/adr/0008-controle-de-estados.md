# ADR 0008 — Controle de estados da máquina: enum + tabela de transições

Data: 30/11/2026. Status: **Aceito** em 30/11/2026: PR #42 aprovado por outro integrante (pedro-henryk), regra 3 de `docs/adr/README.md`; specs da onda 2 confirmadas pelo responsável.
Requisitos: RN02, RN04, RN05, RN07, RN08, ENG-DOC (decisão sobre padrão de projeto). Issues: #9 (implementa), #10 (dona do tema na lista de ADRs pendentes), #11, #13, #15, #34 (documento de projeto). PR: `docs/specs/wave-2`.

## Contexto
A máquina tem quatro estados (PRONTA, PREPARANDO, AGUARDANDO_LIMPEZA, MANUTENCAO) e as regras RN04, RN05, RN07 e RN08 definem quando muda de um para outro. O PDF cita o padrão State como exemplo para "transições de estado" e pede, no documento de projeto, o problema, o padrão considerado, benefícios e custos, ou a justificativa para uma solução mais simples.

Fatos do código e das specs:
- `EstadoMaquina` já é um `StrEnum` gravado como texto na tabela `maquina` (#4).
- `Maquina` é um `dataclass` imutável; as regras são funções puras que devolvem uma máquina nova, e os serviços gravam pela unidade de trabalho (ADR 0002).
- Os estados não têm comportamento próprio além de permitir ou recusar uma operação. O que muda por estado é só o destino e o erro.
- As operações do cliente recusadas por estado usam códigos diferentes por estado (409 `MAQUINA_OCUPADA`, 503 `MAQUINA_EM_MANUTENCAO`, 503 `LIMPEZA_PENDENTE`); as do operador usam 409 `ESTADO_INVALIDO` (ADR 0003, D-4a, D-4f).

## Decisão
1. **Sem classes de estado.** O estado continua o `EstadoMaquina` atual.
2. **Uma tabela de transições** em `domain/state.py`: `TRANSICOES: Mapping[tuple[EstadoMaquina, EventoMaquina], EstadoMaquina]`, com sete pares (spec da [P09], seção "Interfaces públicas"). `transicionar(estado, evento, *, limpeza_pendente=False)` devolve o destino ou lança `EstadoInvalidoError`.
3. **Limpeza pendente como parâmetro.** Ao concluir um preparo ou sair da manutenção, `limpeza_pendente=True` troca o destino PRONTA por AGUARDANDO_LIMPEZA (RN07, RN08). O valor vem de `limpeza_pendente(maquina)` (`preparos_desde_limpeza >= 30`, [P13]).
4. **Guarda do cliente separada.** `domain/guards.exigir_pronta(estado)` traduz o estado nos três erros do cliente antes de qualquer transição, para manter os códigos do ADR 0003.
5. Cada issue que muda estado usa `transicionar`; nenhuma compara estados à mão para decidir destino.

## Consequências
- Todas as transições ficam numa tabela de sete linhas, que é ao mesmo tempo código, documentação e base do diagrama de estados do documento de projeto (#34).
- O teste da tabela é exaustivo: os 7 pares válidos e os 17 inválidos (`test_transition_table`, `test_invalid_transitions_raise`).
- Persistência simples: o estado é um texto; não há classe para reconstruir na leitura.
- Custo: comportamento que dependa do estado e não seja só "destino ou erro" teria de ficar fora da tabela. Hoje não há nenhum no PDF.
- Se surgir comportamento por estado (por exemplo, uma operação que faz coisas diferentes em cada estado), reavaliar com um ADR novo que substitua este.

## Alternativas consideradas
| Alternativa | Benefícios | Custos no contexto | Motivo da rejeição |
|---|---|---|---|
| Padrão State (uma classe por estado, com métodos `aceitar_pedido`, `entrar_manutencao` etc.) | Comportamento por estado isolado; aberto a estados novos | Quatro classes e uma interface para decidir só destino ou erro; conversão texto ↔ objeto no repository; 6 eventos × 4 estados viram 24 métodos, a maioria "não permitido" | Os estados não têm comportamento próprio; a tabela diz o mesmo em sete linhas |
| `if`/`match` espalhado em cada serviço | Nada novo a aprender | Regras de transição repetidas em cinco issues; fácil uma divergir da outra; não há lugar único para testar | Risco de inconsistência entre [P09], [P10], [P11], [P13] e [P15] |
| Biblioteca de máquina de estados (ex.: `transitions`) | Recursos prontos (callbacks, diagramas) | Dependência nova, API própria para cinco pessoas aprenderem a uma semana da entrega | Ganho pequeno para sete transições |

## Referências
- PDF, seção "Padrões de projeto" e "Estados da máquina".
- Specs: [P09](../../.kiro/specs/9-aceitar-pedido/design.md), [P10](../../.kiro/specs/10-concluir-preparo/design.md), [P11](../../.kiro/specs/11-cancelar-pedido/design.md), [P13](../../.kiro/specs/13-manutencao/design.md).
- Contrato C-10 em [docs/contratos/wave-2.md](../contratos/wave-2.md).
