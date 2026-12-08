# Design — [P10] Concluir preparo e controlar estados (#10)

Requisitos: [requirements.md](requirements.md). Status: **aprovada** (PR #42, 30/11/2026). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md). Padrão: [ADR 0008](../../../docs/adr/0008-controle-de-estados.md) (proposto na spec da [P09]; esta issue era a dona do tema na lista de ADRs pendentes).

## Visão geral
```mermaid
sequenceDiagram
  participant R as Rota (qualquer)
  participant S as Serviço
  participant P as atualizar_preparo
  participant U as UnitOfWork
  R->>S: operação
  S->>U: with uow_factory() as uow
  S->>P: atualizar_preparo(uow, clock.now())
  P->>U: maquina.get()
  alt PREPARANDO e agora >= previsao_termino
    P->>U: pedidos.get_em_preparo()
    P->>U: pedidos.save(pedido.concluir())
    P->>U: maquina.save(contador + 1, estado_apos_conclusao)
  end
  P-->>S: Maquina atualizada
  S->>S: regra da operação
  S->>U: commit no fim do bloco
```
Sem timer e sem thread: o status é calculado na próxima operação (sugestão do PDF em RN04). A transação com `BEGIN IMMEDIATE` (ADR 0002) impede duas conclusões simultâneas; dentro dela, a segunda chamada já vê o pedido CONCLUIDO.

## Contratos
- **Publica C-13**: corpo de `atualizar_preparo` (assinatura de C-07 inalterada), `PedidoService.consultar`, `PedidoConsultado`, `GET /pedidos/{id}`.
- **Consome**: C-03, C-04, C-05, C-10 (`estado_apos_conclusao`), C-11 (`Pedido.concluir`, `PedidoRepository.get_em_preparo/save/get`), C-12 (`format_instant`).

## Arquivos
```text
src/maquina_cafe/services/preparation.py     corpo de atualizar_preparo (substitui o esboço da P07)
src/maquina_cafe/services/orders.py          + PedidoConsultado, PedidoService.consultar
src/maquina_cafe/api/routes/orders.py        + PedidoResponse, GET /pedidos/{id}
tests/unit/conftest.py                       fixture memory_uow (repositories em memória)
tests/unit/test_preparation.py
tests/integration/test_preparation_api.py
```

## Interfaces públicas
```python
# services/preparation.py (C-07; assinatura fixa)
def atualizar_preparo(uow: UnitOfWork, agora: datetime) -> Maquina:
    """Conclui o pedido em preparo se agora >= previsao_termino. Idempotente.

    Grava pedido, contador e estado na unidade de trabalho recebida (sem commit próprio).
    Máquina fora de PREPARANDO: devolve a máquina lida, sem gravar.
    PREPARANDO sem pedido EM_PREPARO: inconsistência; lança RuntimeError (vira 500)."""


# services/orders.py
@dataclass(frozen=True)
class PedidoConsultado:
    pedido: Pedido
    produto: str


class PedidoService:
    def consultar(self, pedido_id: int) -> PedidoConsultado: ...  # PedidoNaoEncontradoError
```
- Contador: `replace(maquina, preparos_desde_limpeza=maquina.preparos_desde_limpeza + 1)`, depois `estado=estado_apos_conclusao(maquina_incrementada)`.
- `consultar`: `atualizar_preparo` primeiro, depois `uow.pedidos.get(pedido_id)`; nome do produto por `obter_receita(pedido.produto_id).nome`.
- Repositories em memória para os testes unitários: fixture `memory_uow` (`InMemoryUnitOfWork` com `maquina`, `estoque`, `precos` e `pedidos`) em `tests/unit/conftest.py`, criada aqui e reutilizável pelas issues seguintes. Fica fora de `tests/conftest.py` para não disputar o arquivo com outras issues.

## Modelo de dados
Nenhuma mudança: usa `pedido.status`, `pedido.concluido_em` (migração `0003`, [P09]) e `maquina.preparos_desde_limpeza` (`0001`).

## Contrato HTTP
`GET /pedidos/{id}` → 200 (`PedidoResponse(ApiModel)`):
```json
{"id": 1, "produto": "Cappuccino", "acucar": 2, "status": "CONCLUIDO", "preco": 6.50,
 "previsaoTermino": "2026-11-30T14:00:12-03:00"}
```
Inclui os campos do exemplo 5 do PDF (`id`, `produto`, `status`) e os de `POST /pedidos` que não mudam. `creditoRestante` não aparece: é do momento da aceitação.

| Situação | HTTP | `erro` |
|---|---|---|
| `id` não inteiro (`/pedidos/abc`) | 400 | `DADOS_INVALIDOS` com `detalhes` `[{campo: "id", motivo: "TIPO_INVALIDO"}]` |
| Pedido inexistente | 404 | `PEDIDO_NAO_ENCONTRADO` |

## Testes
Relógio: `FakeClock` com início em 30/11/2026 17:00:00 UTC; cappuccino (12 s), previsão 17:00:12.

| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_update_before_deadline_keeps_preparing` | `tests/unit/test_preparation.py` | unitário | em previsão − 1 s: pedido EM_PREPARO, máquina PREPARANDO, contador igual, nada gravado | 1.2 |
| `test_update_at_deadline_concludes` | `tests/unit/test_preparation.py` | unitário | em previsão exata: pedido CONCLUIDO com `concluido_em` = previsão, contador + 1, máquina PRONTA | 1.1 |
| `test_update_is_idempotent` | `tests/unit/test_preparation.py` | unitário | três chamadas depois da previsão somam 1 ao contador uma única vez | 2.1 |
| `test_update_outside_preparing_does_nothing` | `tests/unit/test_preparation.py` | unitário | em PRONTA, MANUTENCAO e AGUARDANDO_LIMPEZA devolve a máquina sem gravar nada | 1.1 |
| `test_update_preparing_without_order_raises` | `tests/unit/test_preparation.py` | unitário | PREPARANDO sem pedido EM_PREPARO lança `RuntimeError` | 1.1 |
| `test_get_order_status_follows_clock` | `tests/integration/test_preparation_api.py` | integração | `GET /pedidos/1` em +11 s → `EM_PREPARO`; em +12 s → `CONCLUIDO`, com os seis campos e o corpo bruto `"preco":6.50` | 1.1, 1.2, 4.1 |
| `test_repeated_reads_count_completion_once` | `tests/integration/test_preparation_api.py` | integração | depois de +12 s, três `GET /pedidos/1` e um `GET /status` deixam `preparos_desde_limpeza` = 1 | 2.1 |
| `test_completion_after_restart` | `tests/integration/test_preparation_api.py` | integração | pedido criado, aplicação descartada, aplicação nova no mesmo banco com relógio em +30 s: `CONCLUIDO`, contador 1 | 2.2 |
| `test_new_order_after_deadline_is_accepted` | `tests/integration/test_preparation_api.py` | integração | em +12 s, sem consulta antes, `POST /pedidos` → 201; o primeiro pedido fica CONCLUIDO e o contador 1 | 3.2 |
| `test_status_after_deadline_is_pronta` | `tests/integration/test_preparation_api.py` | integração | `GET /status` em +11 s → PREPARANDO; em +12 s → PRONTA | 3.1 |
| `test_cancelled_order_is_not_concluded` | `tests/integration/test_preparation_api.py` | integração | pedido gravado CANCELADO pela unidade de trabalho e máquina PRONTA: em +30 s o contador continua 0 | 2.3 |
| `test_completion_is_atomic` | `tests/integration/test_preparation_api.py` | integração | com `uow.maquina.save` falhando depois de `pedidos.save`, `GET /pedidos/1` → 500 e o banco continua com EM_PREPARO e contador 0 | 1.3 |
| `test_get_unknown_order` | `tests/integration/test_preparation_api.py` | integração | `GET /pedidos/99` → 404 `PEDIDO_NAO_ENCONTRADO`; `GET /pedidos/abc` → 400 com `motivo` `TIPO_INVALIDO` | 4.2 |
| `test_openapi_documents_get_order` | `tests/integration/test_preparation_api.py` | integração | `/openapi.json` tem `GET /pedidos/{id}` com 200, 400 e 404 | 4.3 |

Requisito 5 vale para todos: o revisor confere que nenhum teste usa `time.sleep`.

## Riscos
| Risco | Mitigação |
|---|---|
| Alguma operação esquecer de chamar `atualizar_preparo` | Regra no contrato C-07 e no checklist das specs; `test_new_order_after_deadline_is_accepted` e `test_status_after_deadline_is_pronta` falham se `POST /pedidos` ou `GET /status` esquecerem |
| Rota `GET /pedidos/{id}` sem dona no plano original | Atribuída a esta issue pelo responsável em 30/11/2026 |
| Relógio do sistema muda para trás | Fora do escopo; a conclusão usa só `agora >= previsao_termino` |

## Desvios da implementação (30/11/2026)
1. **Fixture `em_preparo`** em `tests/integration/conftest.py`: com o corpo de `atualizar_preparo`, uma máquina PREPARANDO sem pedido EM_PREPARO é inconsistente (`RuntimeError`). Os testes de [P07], [P08] e [P09] que gravavam PREPARANDO direto no banco passam a criar um pedido real.
2. **`memory_uow` só com máquina, estoque e pedidos**, os repositories que os testes unitários usam; as issues seguintes acrescentam o que precisarem.
