# Design — [P11] Cancelar pedido sem repor ingredientes (#11)

Requisitos: [requirements.md](requirements.md). Status: **rascunho para aprovação** (30/11/2026). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md).

## Visão geral
```mermaid
flowchart LR
  Route["api/routes/orders.py: POST /pedidos/{id}/cancelar"] --> Service["services/orders.py: PedidoService.cancelar"]
  Service --> Prep["atualizar_preparo (C-07, C-13)"]
  Service --> Domain["domain/order.py: cancelar_pedido"]
  Domain --> Pedido["Pedido.cancelar (C-11)"]
  Domain --> State["transicionar(PREPARANDO, PEDIDO_CANCELADO) (C-10)"]
  Service -->|maquina, pedidos| Uow["UnitOfWork (C-03)"]
```
A corrida entre cancelar e terminar é resolvida pela ordem dentro da transação: `atualizar_preparo` conclui o que já venceu, e só então o cancelamento é avaliado. Com `BEGIN IMMEDIATE` (ADR 0002), duas requisições de cancelamento se serializam; a segunda encontra o pedido CANCELADO.

## Contratos
- **Não publica contrato novo.** Acrescenta `cancelar_pedido` e `CancelamentoPedido` ao fim de `domain/order.py`, `PedidoCancelado` e `PedidoService.cancelar` a `services/orders.py`, e a rota a `api/routes/orders.py`.
- **Consome**: C-03, C-04, C-05, C-07, C-10, C-11 (`Pedido.cancelar`, `PedidoRepository.get/save`), C-12, C-13 (`atualizar_preparo` com corpo).

## Arquivos
```text
src/maquina_cafe/domain/order.py            + CancelamentoPedido, cancelar_pedido
src/maquina_cafe/services/orders.py         + PedidoCancelado, PedidoService.cancelar
src/maquina_cafe/api/routes/orders.py       + CancelamentoResponse, POST /pedidos/{id}/cancelar
tests/unit/test_order_cancel.py
tests/integration/test_cancel_api.py
```

## Interfaces públicas
```python
# domain/order.py
@dataclass(frozen=True)
class CancelamentoPedido:
    maquina: Maquina
    pedido: Pedido


def cancelar_pedido(maquina: Maquina, pedido: Pedido, agora: datetime) -> CancelamentoPedido:
    """pedido.cancelar(agora) (PedidoNaoCancelavelError se não EM_PREPARO);
    crédito + pedido.preco_centavos; estado = transicionar(maquina.estado, PEDIDO_CANCELADO).
    Estoque e contador não mudam."""


# services/orders.py
@dataclass(frozen=True)
class PedidoCancelado:
    pedido: Pedido
    valor_devolvido_centavos: int
    credito_centavos: int


class PedidoService:
    def cancelar(self, pedido_id: int) -> PedidoCancelado: ...
```
`cancelar`: numa unidade de trabalho, `agora = clock.now()`, `maquina = atualizar_preparo(uow, agora)`, `pedido = uow.pedidos.get(pedido_id)` (`None` → `PedidoNaoEncontradoError`), `resultado = cancelar_pedido(maquina, pedido, agora)`, `uow.pedidos.save(resultado.pedido)`, `uow.maquina.save(resultado.maquina)`.

Pelo D-4b, a soma nunca passa de R$ 50,00: enquanto o pedido está em preparo o saldo só diminui (troco), e a restituição devolve o que saiu desse saldo. `cancelar_pedido` não verifica `LIMITE_CREDITO_CENTAVOS`; o teste `test_refund_never_exceeds_limit` documenta o caso extremo.

## Modelo de dados
Nenhuma mudança: usa `pedido.status` e `pedido.cancelado_em` (migração `0003`, [P09]).

## Contrato HTTP
`POST /pedidos/{id}/cancelar`, sem corpo. Exemplo: crédito R$ 10,00, cappuccino (R$ 6,50) aceito, cancelado 5 s depois:
```json
{"id": 1, "status": "CANCELADO", "valorDevolvido": 6.50, "credito": 10.00}
```

| Situação | HTTP | `erro` |
|---|---|---|
| `id` não inteiro | 400 | `DADOS_INVALIDOS` com `detalhes` |
| Pedido inexistente | 404 | `PEDIDO_NAO_ENCONTRADO` |
| CONCLUIDO (inclusive vencido agora) ou CANCELADO | 409 | `PEDIDO_NAO_CANCELAVEL` ("Só é possível cancelar pedidos em preparo.") |

## Testes
Relógio: `FakeClock` em 30/11/2026 17:00:00 UTC; cappuccino (12 s, R$ 6,50) com 2 açúcares e crédito R$ 10,00.

| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_cancel_domain_refunds_price` | `tests/unit/test_order_cancel.py` | unitário | `cancelar_pedido` com crédito 350 e pedido de 650 devolve crédito 1000, PRONTA, pedido CANCELADO com `cancelado_em` = agora truncado, contador igual | 1.1, 1.3 |
| `test_cancel_domain_rejects_finished_orders` | `tests/unit/test_order_cancel.py` | unitário | pedido CONCLUIDO ou CANCELADO lança `PedidoNaoCancelavelError` | 2.1 |
| `test_cancel_refunds_price_without_restoring_stock` | `tests/integration/test_cancel_api.py` | integração | em +5 s → 200 com corpo bruto `{"id":1,"status":"CANCELADO","valorDevolvido":6.50,"credito":10.00}`; estoque continua descontado; máquina PRONTA; contador 0 | 1.1–1.3, 3.1 |
| `test_cancel_uses_charged_price` | `tests/integration/test_cancel_api.py` | integração | com o preço do cappuccino mudado para 9,00 depois do pedido, a restituição é 6,50 | 1.4 |
| `test_cancel_twice_refunds_once` | `tests/integration/test_cancel_api.py` | integração | segundo cancelamento → 409 `PEDIDO_NAO_CANCELAVEL`; crédito continua 10,00 | 2.1, 2.4 |
| `test_cancel_race_with_completion` | `tests/integration/test_cancel_api.py` | integração | em +11 s o cancelamento é aceito; num pedido novo, em previsão exata, a resposta é 409 e o pedido fica CONCLUIDO com contador + 1 | 2.3 |
| `test_cancel_after_completion_changes_nothing` | `tests/integration/test_cancel_api.py` | integração | em +30 s → 409; crédito 3,50, estoque e estado PRONTA iguais aos de antes da chamada | 2.1 |
| `test_cancel_unknown_order` | `tests/integration/test_cancel_api.py` | integração | `/pedidos/99/cancelar` → 404 `PEDIDO_NAO_ENCONTRADO`; `/pedidos/abc/cancelar` → 400 `TIPO_INVALIDO` | 2.2 |
| `test_cancel_rollback_on_midway_failure` | `tests/integration/test_cancel_api.py` | integração | com `uow.maquina.save` falhando depois de `pedidos.save`, resposta 500; pedido continua EM_PREPARO e crédito 3,50 | 1.5 |
| `test_cancelled_order_never_completes` | `tests/integration/test_cancel_api.py` | integração | depois de cancelar, em +30 s `GET /pedidos/1` mostra `CANCELADO` e o contador continua 0 | 1.3 |
| `test_refund_never_exceeds_limit` | `tests/integration/test_cancel_api.py` | integração | crédito 50,00, pedido de 6,50 (saldo 43,50), cancelamento → 50,00, nunca acima | D-4b |
| `test_openapi_documents_cancel` | `tests/integration/test_cancel_api.py` | integração | `/openapi.json` tem a rota com 200, 400, 404 e 409 e a frase sobre ingredientes na descrição | 3.2 |

## Riscos
| Risco | Mitigação |
|---|---|
| Nome `valorDevolvido` também aparece no troco (exemplo 7 do PDF), onde é dinheiro entregue | A descrição da rota e do campo dizem que aqui o valor volta ao crédito; o nome segue a lista de campos do ADR 0005 |
| Depende do corpo de `atualizar_preparo` ([P10]) | Começar com o PR da [P10] aberto (kickoff); `test_cancel_race_with_completion` só passa com o corpo real |
