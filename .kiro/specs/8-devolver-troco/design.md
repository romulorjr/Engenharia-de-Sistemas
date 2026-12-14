# Design — [P08] Devolver troco (#8)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado e mesclado em `main` com o código ([PR #60](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/60)).

## Interfaces públicas
```python
# domain/credit.py (acrescentado ao C-09)
# RN06: (valor devolvido, máquina com crédito 0), em qualquer estado
def devolver_troco(maquina: Maquina) -> tuple[int, Maquina]: ...


# services/credit.py (acrescentado ao C-15)
@dataclass(frozen=True)
class Troco:
    valor_devolvido_centavos: int
    credito_centavos: int


class CreditoService:
    def devolver_troco(self) -> Troco: ...
```
`devolver_troco` do serviço: numa unidade de trabalho, `maquina = atualizar_preparo(uow, agora)`, `valor, nova = devolver_troco(maquina)`, `uow.maquina.save(nova)`. O `BEGIN IMMEDIATE` da unidade de trabalho (ADR 0002) serializa duas chamadas: a segunda lê o crédito já zerado.

## Modelo de dados
Nenhuma mudança.

## Contrato HTTP
`POST /troco`, sem corpo → 200 `{"valorDevolvido": 3.50, "credito": 0.00}` (`TrocoResponse(ApiModel)`: `valor_devolvido: ReaisSaida`, `credito: ReaisSaida`). Sem erros próprios.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_devolver_troco_in_any_state` | `tests/unit/test_credit.py` | unitário | nos quatro estados, devolve o crédito e a máquina com crédito 0, estado e contador iguais | 1.1, 1.2 |
| `test_change_returns_all_credit_and_zeroes_it` | `tests/integration/test_change_api.py` | integração | com 3,50, `POST /troco` → corpo bruto `{"valorDevolvido":3.50,"credito":0.00}`; `GET /status` mostra 0.00 | 1.1, 3.1 |
| `test_change_with_zero_credit` | `tests/integration/test_change_api.py` | integração | sem crédito → 200 `{"valorDevolvido":0.00,"credito":0.00}` | 1.3 |
| `test_change_all_states` | `tests/integration/test_change_api.py` | integração | em PREPARANDO, MANUTENCAO e AGUARDANDO_LIMPEZA → 200 e crédito zerado; estado inalterado | 1.2 |
| `test_change_concurrent_requests_return_credit_once` | `tests/integration/test_change_api.py` | integração | duas threads pedem troco de 20,00 ao mesmo tempo, 10 vezes: em cada vez, a soma devolvida é 20,00 | 2.1 |
| `test_openapi_documents_change` | `tests/integration/test_change_api.py` | integração | `/openapi.json` tem `POST /troco` com 200 e `TrocoResponse` | 3.2 |
