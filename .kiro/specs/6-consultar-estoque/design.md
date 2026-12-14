# Design — [P06] Consultar estoque e alertas (#6)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado no [PR #67](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/67) e mesclado em `main` pelo [PR #73](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/73).

## Interfaces públicas
```python
# domain/stock.py (acrescentado ao C-01)
LIMIARES_ALERTA: Mapping[ItemEstoque, int]  # 400, 100, 200, 80, 60, 10


# EST01: alerta estritamente abaixo do limiar
def nivel_baixo(item: ItemEstoque, quantidade: int) -> bool: ...


# services/stock.py
@dataclass(frozen=True)
class NivelReservatorio:
    item: ItemEstoque
    atual: int
    capacidade: int
    nivel_baixo: bool


class EstoqueService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def consultar(self) -> list[NivelReservatorio]: ...
```
- `EstoqueService` recebe o relógio porque o reabastecimento ([P14]) usa o mesmo serviço e chama `atualizar_preparo`. A consulta não depende do estado e não chama.
- Rota em `api/routes/stock.py`, que a [P14] completa com `POST /operador/estoque/reabastecer`.

## Contrato HTTP
`GET /operador/estoque`, `Authorization: Bearer <token>` → 200 (exemplo 9 do PDF):
```json
{"reservatorios": [{"item": "agua", "atual": 1960, "capacidade": 2000, "nivelBaixo": false}, ...]}
```
Sem token válido: 401 `NAO_AUTORIZADO` ("Token ausente ou inválido.", exemplo 8 do PDF).

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_alert_thresholds_match_pdf` | `tests/unit/test_stock_alerts.py` | unitário | `LIMIARES_ALERTA` igual ao EST01, para os seis itens | 2.1 |
| `test_stock_alert_boundaries` | `tests/unit/test_stock_alerts.py` | unitário | para cada item: limiar → falso; limiar − 1 → verdadeiro; 0 → verdadeiro | 2.1, 2.2 |
| `test_stock_endpoint_pdf_example` | `tests/integration/test_stock_api.py` | integração | depois do pedido do exemplo do PDF (cappuccino, 2 açúcares), a resposta é a do exemplo 9 | 1.1, 1.2, 4.1 |
| `test_stock_endpoint_reports_low_levels` | `tests/integration/test_stock_api.py` | integração | com café 99 e copos 10, `nivelBaixo` só no café | 2.1, 2.2 |
| `test_stock_requires_token` | `tests/integration/test_stock_api.py` | integração | sem token → 401 com o corpo do exemplo 8 do PDF | 3.1 |
| `test_openapi_documents_stock` | `tests/integration/test_stock_api.py` | integração | `/openapi.json` tem a rota com segurança e 200 e 401 | 4.1 |
