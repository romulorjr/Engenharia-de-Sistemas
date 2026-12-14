# Design — [P17] Consultar relatório por período (#17)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado e mesclado em `main` com o código ([PR #77](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/77)).

## Interfaces públicas
```python
# domain/report.py
@dataclass(frozen=True)
class VendaBebida:
    produto_id: int
    produto: str
    quantidade: int
    faturamento_centavos: int


@dataclass(frozen=True)
class Relatorio:
    inicio: datetime
    fim: datetime
    quantidade_total: int
    faturamento_total_centavos: int
    por_bebida: tuple[VendaBebida, ...]


def validar_periodo(inicio: datetime, fim: datetime) -> None: ...  # DadosInvalidosError
def gerar_relatorio(inicio: datetime, fim: datetime, pedidos: Iterable[Pedido]) -> Relatorio: ...


# services/unit_of_work.py: PedidoRepository (acrescentado ao C-11)
def list_concluidos(self, inicio: datetime, fim: datetime) -> list[Pedido]: ...


# api/time.py (acrescentado ao C-12)
def parse_instant(valor: object) -> datetime: ...  # PydanticCustomError FORMATO_INVALIDO
```
- A consulta usa `BETWEEN` nos instantes UTC gravados; `gerar_relatorio` filtra de novo, para a regra ficar no domínio e ser testada sem banco.
- `parse_instant` valida o formato por expressão regular antes do `datetime.fromisoformat`, porque este aceita data sem hora como meia-noite (nota da D-Q6) e outras variantes fora do contrato.

## Contrato HTTP
`GET /operador/relatorio?from=2026-11-01T00:00:00&to=2026-11-30T23:59:59`, `Authorization: Bearer <token>`:
```json
{"from": "2026-11-01T00:00:00-03:00", "to": "2026-11-30T23:59:59-03:00", "quantidadeTotal": 3,
 "faturamentoTotal": 17.00,
 "porBebida": [{"produtoId": 1, "produto": "Café expresso", "quantidade": 1, "faturamento": 4.00},
               {"produtoId": 4, "produto": "Cappuccino", "quantidade": 2, "faturamento": 13.00}]}
```

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_report_counts_only_concluded_by_charged_price` | `tests/unit/test_report.py` | unitário | concluídos somados pelo preço cobrado; EM_PREPARO e CANCELADO fora; por bebida em ordem de id | 1.1, 1.2, 1.4 |
| `test_report_period_is_inclusive` | `tests/unit/test_report.py` | unitário | conclusão exatamente em `from` e em `to` conta; um segundo fora não conta | 2.1 |
| `test_report_rejects_inverted_period` | `tests/unit/test_report.py` | unitário | `from` > `to` lança `DadosInvalidosError` com a mensagem; `from` = `to` é aceito | 2.4 |
| `test_parse_instant_accepted_formats` | `tests/unit/test_time.py` | unitário | sem fuso → −03:00; `Z`; `+00:00`; fração de segundo | 2.2 |
| `test_parse_instant_rejects_invalid` | `tests/unit/test_time.py` | unitário | data sem hora, `30/11/2026`, data inexistente, número e texto vazio lançam `FORMATO_INVALIDO` | 2.3 |
| `test_sales_report_period_and_cancellations` | `tests/integration/test_report_api.py` | integração | três pedidos concluídos, um cancelado e um em preparo: corpo bruto do design | 1, 2.5 |
| `test_report_includes_due_preparation` | `tests/integration/test_report_api.py` | integração | pedido vencido sem consulta antes entra no relatório | 1.3 |
| `test_report_period_timezones` e `test_report_invalid_input` | `tests/integration/test_report_api.py` | integração | o mesmo período em −03:00, `Z` e `+00:00` dá o mesmo resultado; data sem hora, ausente e invertido → 400 | 2.2–2.4 |
| `test_report_requires_token` | `tests/integration/test_report_api.py` | integração | sem token → 401 | 3.1 |
| `test_openapi_documents_report` | `tests/integration/test_report_api.py` | integração | `/openapi.json` tem `from` e `to` obrigatórios com padrão, segurança e 200, 400, 401 | 3.2 |
