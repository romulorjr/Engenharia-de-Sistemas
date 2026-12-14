# Specs da onda 2 — índice

> **Registro histórico (30/11/2026).** Este arquivo orientou a execução paralela da onda 2 e não é mais atualizado. Todas as issues e rotas que ele cita estão em `main` desde 09/12/2026; situação final no [CONTEXT](../../CONTEXT.md#estado-atual) e na [matriz](../../rastreabilidade.md).

Atualizado em 30/11/2026. As specs ficam em `.kiro/specs/<número>-<resumo>/`, como manda o steering; este arquivo só as reúne. **Aprovadas** com o PR #42 (revisão de pedro-henryk, 30/11/2026); decisões confirmadas pelo responsável em 30/11 na tabela abaixo.

Cada spec tem `requirements.md` (critérios no formato SE/QUANDO … DEVE), `design.md` (interfaces públicas, mudanças no modelo de dados, contrato HTTP, lista exata de testes com um critério de aceite por teste) e `tasks.md` (passos curtos). As assinaturas compartilhadas estão em [docs/contratos/wave-2.md](../../contratos/wave-2.md) (PR `docs/contratos/wave-2`).

| Issue (título no GitHub) | Spec | Rotas | Migração | Testes | Contratos que publica | Contratos que consome |
|---|---|---|---|---|---|---|
| [P05] Implementar cardápio e disponibilidade (#5) | [5-cardapio-disponibilidade](../../../.kiro/specs/5-cardapio-disponibilidade/design.md) | `GET /produtos` | `0002_price_table` | 16 | C-08 | C-01, C-02, C-03, C-04 |
| [P07] Inserir crédito e validar limites (#7) | [7-credito-limites](../../../.kiro/specs/7-credito-limites/design.md) | `POST /credito`, `GET /status` | — | 14 | C-09, C-15, esboço de C-07 | C-01, C-03, C-04, C-05 |
| [P09] Aceitar pedido e debitar atomicamente (#9) | [9-aceitar-pedido](../../../.kiro/specs/9-aceitar-pedido/design.md) | `POST /pedidos` | `0003_order_table` | 18 | C-10, C-11 | C-01, C-02, C-03, C-04, C-05, C-07, C-08, C-09, C-12 |
| [P10] Concluir preparo e controlar estados (#10) | [10-concluir-preparo](../../../.kiro/specs/10-concluir-preparo/design.md) | `GET /pedidos/{id}` | — | 14 | C-13, corpo de C-07 | C-03, C-04, C-05, C-10, C-11, C-12 |
| [P11] Cancelar pedido sem repor ingredientes (#11) | [11-cancelar-pedido](../../../.kiro/specs/11-cancelar-pedido/design.md) | `POST /pedidos/{id}/cancelar` | — | 12 | — | C-03, C-04, C-05, C-07, C-10, C-11, C-12, C-13 |
| [P13] Entrar e sair da manutenção (#13) | [13-manutencao](../../../.kiro/specs/13-manutencao/design.md) | `POST /operador/manutencao` | — | 12 | C-14 | C-01, C-03, C-04, C-05, C-06, C-07, C-10 |

Total: 86 testes planejados, 7 rotas das 14 do PDF. As 14 rotas estão implementadas e testadas em `main`; os nomes reais dos testes estão na [matriz](../../rastreabilidade.md).

## Decisões que as specs propõem
Todas confirmadas em 30/11/2026 (aprovação do PR #42 e decisões do responsável).

| Decisão | Onde | Motivo |
|---|---|---|
| Estados por enum + tabela de transições, sem padrão State | [ADR 0008](../../adr/0008-controle-de-estados.md) (Aceito) | Os estados não têm comportamento próprio; sete transições numa tabela testável por inteiro |
| Instantes na API com deslocamento −03:00 e precisão de segundos; `criado_em` truncado, `previsao_termino` arredondado para cima, `concluido_em = previsao_termino` | spec da [P09], requisito 3; contrato C-12 | O pedido nunca conclui antes do tempo da receita; o relatório ([P17]) compara instantes inteiros |
| `GET /status` na [P07] e `GET /pedidos/{id}` na [P10] | specs da [P07] e da [P10] | Rotas do PDF sem issue própria; atribuídas pelo responsável em 30/11/2026 |
| `atualizar_preparo` chamado no início de todo serviço que lê ou muda estado, crédito ou pedidos | contrato C-07 | ADR 0003 item 5 e sugestão do PDF em RN04 (sem timer) |
| Índice único parcial: no máximo um pedido EM_PREPARO | spec da [P09], migração `0003` | Segunda barreira, além do `BEGIN IMMEDIATE`, contra dois pedidos aceitos juntos |
| Módulos em inglês: `services/preparation.py` (e não `preparo.py`), `api/routes/products.py`, `credit.py`, `orders.py`, `maintenance.py` | specs | Regra de nomenclatura de 27/11 (módulos em inglês) |

## Ordem de implementação
[P05] e [P07] em paralelo → [P09] → [P10] → [P11]. [P13] em paralelo com [P09], com o teste de preparo vencido depois da [P10]. Todas dependem da [P04] parte 3 (unidade de trabalho) e as rotas da [P12] parte 2 (`ApiModel`, `ROUTERS`, `require_operator`, `format_instant`).
