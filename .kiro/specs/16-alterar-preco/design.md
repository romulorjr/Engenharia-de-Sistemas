# Design — [P16] Alterar preço de bebida (#16)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado e mesclado em `main` com o código ([PR #76](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/76)).

## Interfaces públicas
```python
# domain/catalog.py (acrescentado ao C-08)
# RN10: DadosInvalidosError se preço <= 0
def validar_preco(preco_centavos: int) -> int: ...


# services/catalog.py
class CardapioService:
    def alterar_preco(self, produto_id: int, preco_centavos: int) -> ItemCardapio: ...
```
`alterar_preco`: `obter_receita` (404), `validar_preco` (400), depois numa unidade de trabalho `uow.precos.set` e a disponibilidade com o estoque atual. Sem `atualizar_preparo`: a regra não depende do estado.

## Contrato HTTP
`PUT /operador/produtos/{id}/preco`, `Authorization: Bearer <token>`, corpo `{"preco": 6.75}` (`ReaisEntrada`) → 200 `{"id": 4, "nome": "Cappuccino", "preco": 6.75, "tempoPreparoSegundos": 12, "disponivel": true}`. Rota em `api/routes/products.py`, com o mesmo `ProdutoResponse` de `GET /produtos`.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_validar_preco` | `tests/unit/test_catalog.py` | unitário | 1 e 650 são aceitos; 0 lança `DadosInvalidosError` com a mensagem | 1.2 |
| `test_price_update_and_snapshot` | `tests/integration/test_price_update_api.py` | integração | pedido a 6,50; preço novo 6,75 → 200 com o corpo bruto; `GET /produtos` mostra 6.75; pedido antigo continua 650; pedido novo cobra 675 | 1.1, 1.4, 2.2 |
| `test_price_update_in_any_state` | `tests/integration/test_price_update_api.py` | integração | em MANUTENCAO e AGUARDANDO_LIMPEZA → 200 | 1.1 |
| `test_price_update_validation_errors` | `tests/integration/test_price_update_api.py` | integração | 0 → 400 sem `detalhes`; −1, 6.755, `"x"` e ausente → 400 com o `motivo` esperado; preço inalterado | 1.2 |
| `test_price_update_unknown_drink_and_token` | `tests/integration/test_price_update_api.py` | integração | id 9 → 404; `abc` → 400; sem token → 401 | 1.3, 2.1 |
| `test_openapi_documents_price_update` | `tests/integration/test_price_update_api.py` | integração | `/openapi.json` tem a rota com segurança e 200, 400, 401 e 404 | 2.3 |
