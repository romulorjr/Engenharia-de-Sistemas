# Design — [P14] Reabastecer reservatórios (#14)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado e mesclado em `main` com o código ([PR #51](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/51) e [PR #74](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/74)). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md).

## Visão geral
```mermaid
flowchart LR
  Route["api/routes/stock.py: POST /operador/estoque/reabastecer"] -->|Operador (C-06)| Service["services/stock.py: EstoqueService.reabastecer"]
  Service --> Prep["atualizar_preparo (C-07)"]
  Service --> Domain["domain/refill.py: reabastecer"]
  Service -->|uow.maquina, uow.estoque| Uow["UnitOfWork (C-03)"]
```
Parte 1 (este PR): `domain/refill.py`. Parte 2: serviço e rota, no mesmo `api/routes/stock.py` do `GET /operador/estoque` ([P06]).

## Interfaces públicas
```python
# domain/refill.py
# EstadoInvalidoError fora de MANUTENCAO; CapacidadeExcedidaError acima da capacidade
def reabastecer(maquina: Maquina, item: ItemEstoque, atual: int, quantidade: int) -> int: ...


# services/stock.py (parte 2; o módulo é criado pela [P06])
class EstoqueService:
    def reabastecer(self, item: ItemEstoque, quantidade: int) -> NivelReservatorio: ...
```
- `reabastecer` devolve a quantidade nova. Verifica o estado antes da capacidade (requisito 2.3). `quantidade <= 0` é erro de programação (`ValueError`): a API recusa antes com 400.
- Mensagem do 422: "A reposição ultrapassa a capacidade do reservatório: café 492 + 10 > 500 g." (nome do item e unidade em `domain/refill.py`).
- `EstoqueService.reabastecer`: numa unidade de trabalho, `maquina = atualizar_preparo(uow, agora)`, `atual = uow.estoque.get_all()[item]`, `nova = reabastecer(...)`, `uow.estoque.set(item, nova)`.

## Modelo de dados
Nenhuma mudança: `reservatorio.quantidade` (migração `0001`). A capacidade não é restrição do banco (spec da #4, requisito 5.2).

## Contrato HTTP (parte 2)
`POST /operador/estoque/reabastecer`, `Authorization: Bearer <token>`, corpo `{"item": "cafe", "quantidade": 8}` (`ReabastecimentoRequest(ApiModel)`: `item: ItemEstoque`, `quantidade: StrictInt = Field(gt=0)`).

| Situação | HTTP | Corpo |
|---|---|---|
| Reposto | 200 | `{"item": "cafe", "atual": 500, "capacidade": 500, "nivelBaixo": false}` |
| Sem token válido | 401 | `NAO_AUTORIZADO` |
| `item` inválido, `quantidade` ≤ 0, não inteira ou ausente | 400 | `DADOS_INVALIDOS` com `detalhes` |
| Fora de MANUTENCAO | 409 | `ESTADO_INVALIDO` |
| Passaria da capacidade | 422 | `CAPACIDADE_EXCEDIDA` |

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_refill_adds_quantity_in_maintenance` | `tests/unit/test_refill.py` | unitário | em MANUTENCAO, café 492 + 8 → 500 | 1.1, 2.1 |
| `test_refill_capacity_boundaries` | `tests/unit/test_refill.py` | unitário | para cada item: atual + quantidade = capacidade é aceito; capacidade + 1 lança `CapacidadeExcedidaError` com item e números na mensagem | 2.1, 2.2 |
| `test_refill_rejected_outside_maintenance` | `tests/unit/test_refill.py` | unitário | PRONTA, PREPARANDO e AGUARDANDO_LIMPEZA lançam `EstadoInvalidoError` | 1.2 |
| `test_refill_checks_state_before_capacity` | `tests/unit/test_refill.py` | unitário | fora de MANUTENCAO e acima da capacidade → `EstadoInvalidoError` | 2.3 |
| `test_refill_rejects_non_positive_quantity` | `tests/unit/test_refill.py` | unitário | 0 e −1 lançam `ValueError` | 3.1 |
| `test_refill_endpoint_in_maintenance` | `tests/integration/test_refill_api.py` | integração | em MANUTENCAO, `{"item":"cafe","quantidade":8}` com café 492 → 200 com o corpo da tabela; banco com 500 | 1.1, 4.2 |
| `test_refill_endpoint_errors` | `tests/integration/test_refill_api.py` | integração | 401 sem token; 409 em PRONTA; 422 acima da capacidade; em todos, estoque inalterado | 1.2, 2.2, 4.1 |
| `test_refill_validation_errors` | `tests/integration/test_refill_api.py` | integração | `item` "mel", `quantidade` 0, −1, 1.5 e ausente → 400 com o `motivo` esperado | 3.2 |
| `test_refill_survives_restart` | `tests/integration/test_refill_api.py` | integração | depois da reposição, aplicação nova no mesmo banco mostra o valor novo em `GET /operador/estoque` | 4.3 |
| `test_openapi_documents_refill` | `tests/integration/test_refill_api.py` | integração | `/openapi.json` tem a rota com `bearerAuth` e 200, 400, 401, 409 e 422 | 4.4 |

## Riscos
| Risco | Mitigação |
|---|---|
| Corpo não definido pelo PDF | Formato documentado no OpenAPI e no README; justificado na introdução dos requisitos |
| Depende da [P06] (formato `nivelBaixo`) e da [P13] (entrar em manutenção nos testes de API) | Parte 2 só depois das duas; os testes de API gravam o estado pela unidade de trabalho |
