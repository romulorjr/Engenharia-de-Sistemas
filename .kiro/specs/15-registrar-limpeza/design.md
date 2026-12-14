# Design — [P15] Registrar limpeza obrigatória (#15)

Requisitos: [requirements.md](requirements.md). Status: **rascunho** (30/11/2026); revisado e mesclado em `main` com o código ([PR #75](https://github.com/romulorjr/Engenharia-de-Sistemas/pull/75)).

## Interfaces públicas
```python
# domain/machine.py (movidos de domain/maintenance.py, que os reexporta: C-14 continua valendo)
LIMITE_PREPAROS_LIMPEZA = 30


def limpeza_pendente(maquina: Maquina) -> bool: ...


# domain/state.py (C-10): corpo novo, como combinado em #37
def estado_apos_conclusao(maquina: Maquina) -> EstadoMaquina:
    return transicionar(
        maquina.estado, PREPARO_CONCLUIDO, limpeza_pendente=limpeza_pendente(maquina)
    )


# domain/maintenance.py
# Só em MANUTENCAO (EstadoInvalidoError); zera o contador e continua em MANUTENCAO
def registrar_limpeza(maquina: Maquina) -> Maquina: ...


# services/maintenance.py
class ManutencaoService:
    def registrar_limpeza(self) -> Maquina: ...
```
- `limpeza_pendente` sai de `domain/maintenance.py` para `domain/machine.py` porque `state.py` precisa dela e `maintenance.py` importa `state.py`; manter nos dois lugares criaria import circular.
- Rota em `api/routes/maintenance.py`, ao lado de `POST /operador/manutencao`.

## Contrato HTTP
`POST /operador/limpeza`, `Authorization: Bearer <token>`, sem corpo → 200 `{"estado": "MANUTENCAO", "preparosDesdeLimpeza": 0}`. Fora de MANUTENCAO: 409 `ESTADO_INVALIDO`. Sem token: 401.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_estado_apos_conclusao_requires_cleaning_at_30` | `tests/unit/test_state.py` | unitário | contador 1 e 29 → PRONTA; 30 e 31 → AGUARDANDO_LIMPEZA (substitui o teste da onda 2) | 1.1, 1.2 |
| `test_register_cleaning_in_maintenance` | `tests/unit/test_maintenance.py` | unitário | em MANUTENCAO com contador 30: contador 0, estado MANUTENCAO, crédito igual | 2.1 |
| `test_register_cleaning_rejected_outside_maintenance` | `tests/unit/test_maintenance.py` | unitário | nos outros três estados, `EstadoInvalidoError` | 2.2 |
| `test_cleaning_cycle` | `tests/integration/test_cleaning_api.py` | integração | contador 29 + pedido concluído → AGUARDANDO_LIMPEZA; pedido e crédito → 503 `LIMPEZA_PENDENTE`; troco 200; ENTRAR, limpeza (contador 0), SAIR → PRONTA; pedido aceito | 1, 2.1, 2.3 |
| `test_29th_completion_returns_to_pronta` | `tests/integration/test_cleaning_api.py` | integração | contador 28 + pedido concluído → PRONTA, contador 29 | 1.2 |
| `test_cleaning_errors` | `tests/integration/test_cleaning_api.py` | integração | sem token 401; em PRONTA 409 `ESTADO_INVALIDO`, contador inalterado | 2.2, 2.4 |
| `test_openapi_documents_cleaning` | `tests/integration/test_cleaning_api.py` | integração | `/openapi.json` tem a rota com segurança e 200, 401 e 409 | 3.2 |
