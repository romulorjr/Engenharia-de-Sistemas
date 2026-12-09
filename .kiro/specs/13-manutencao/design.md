# Design — [P13] Entrar e sair da manutenção (#13)

Requisitos: [requirements.md](requirements.md). Status: **aprovada** (PR #42, 30/11/2026). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md).

## Visão geral
```mermaid
flowchart LR
  Route["api/routes/maintenance.py: POST /operador/manutencao"] -->|require_operator (C-06)| Service["services/maintenance.py: ManutencaoService"]
  Service --> Prep["atualizar_preparo (C-07)"]
  Service --> Domain["domain/maintenance.py: entrar_manutencao, sair_manutencao"]
  Domain --> State["domain/state.py: transicionar (C-10)"]
  Service -->|uow.maquina| Uow["UnitOfWork (C-03)"]
```

## Contratos
- **Publica C-14**: `LIMITE_PREPAROS_LIMPEZA`, `limpeza_pendente`, `entrar_manutencao`, `sair_manutencao`, `AcaoManutencao`, `ManutencaoService`, `POST /operador/manutencao`.
- **Consome**: C-01, C-03, C-04, C-05, C-06 (`require_operator`, fixture `auth_headers`), C-07, C-10.

## Arquivos
```text
src/maquina_cafe/domain/maintenance.py         LIMITE_PREPAROS_LIMPEZA, limpeza_pendente, entrar/sair
src/maquina_cafe/services/maintenance.py       AcaoManutencao, ManutencaoService
src/maquina_cafe/api/routes/maintenance.py     ManutencaoRequest, ManutencaoResponse, rota
src/maquina_cafe/api/routes/__init__.py        + router em ROUTERS
tests/unit/test_maintenance.py
tests/integration/test_maintenance_api.py
```

## Interfaces públicas
```python
# domain/maintenance.py
LIMITE_PREPAROS_LIMPEZA = 30


def limpeza_pendente(maquina: Maquina) -> bool:
    return maquina.preparos_desde_limpeza >= LIMITE_PREPAROS_LIMPEZA


def entrar_manutencao(maquina: Maquina) -> Maquina:
    """transicionar(estado, ENTRAR_MANUTENCAO); EstadoInvalidoError fora de PRONTA/AGUARDANDO_LIMPEZA."""


def sair_manutencao(maquina: Maquina) -> Maquina:
    """transicionar(estado, SAIR_MANUTENCAO, limpeza_pendente=limpeza_pendente(maquina))."""


# services/maintenance.py
class AcaoManutencao(StrEnum):
    ENTRAR = "ENTRAR"
    SAIR = "SAIR"


class ManutencaoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def executar(self, acao: AcaoManutencao) -> EstadoMaquina: ...
```
`executar`: numa unidade de trabalho, `maquina = atualizar_preparo(uow, clock.now())`, `nova = entrar_manutencao(maquina)` ou `sair_manutencao(maquina)`, `uow.maquina.save(nova)`.

`limpeza_pendente` fica aqui, e não na [P15], porque a saída da manutenção já precisa dela; a [P15] a usa em `estado_apos_conclusao` (#37).

## Modelo de dados
Nenhuma mudança.

## Contrato HTTP
`POST /operador/manutencao`, `Authorization: Bearer <token>`, corpo `{"acao": "ENTRAR"}` (`ManutencaoRequest(ApiModel)`, `acao: AcaoManutencao`).

| Situação | HTTP | Corpo |
|---|---|---|
| Entrou | 200 | `{"estado": "MANUTENCAO"}` |
| Saiu sem limpeza pendente / com limpeza pendente | 200 | `{"estado": "PRONTA"}` / `{"estado": "AGUARDANDO_LIMPEZA"}` |
| Sem token, token inválido ou expirado | 401 | `NAO_AUTORIZADO`, cabeçalho `WWW-Authenticate: Bearer` |
| `acao` ausente, de outro tipo ou fora de `ENTRAR`/`SAIR` | 400 | `DADOS_INVALIDOS` com `detalhes` (`CAMPO_OBRIGATORIO`, `TIPO_INVALIDO`, `VALOR_INVALIDO`) |
| Entrar em PREPARANDO ou MANUTENCAO; sair fora de MANUTENCAO | 409 | `ESTADO_INVALIDO` |

A autenticação é verificada antes do corpo: sem token, a resposta é 401 mesmo com corpo inválido (`require_operator` é dependência da rota).

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_enter_maintenance_from_allowed_states` | `tests/unit/test_maintenance.py` | unitário | PRONTA e AGUARDANDO_LIMPEZA passam a MANUTENCAO; crédito e contador iguais | 1.1, 2.3 |
| `test_enter_maintenance_rejected` | `tests/unit/test_maintenance.py` | unitário | PREPARANDO e MANUTENCAO lançam `EstadoInvalidoError` | 1.2 |
| `test_exit_maintenance_preserves_pending_cleaning` | `tests/unit/test_maintenance.py` | unitário | contador 0 e 29 → PRONTA; 30 e 31 → AGUARDANDO_LIMPEZA | 2.1 |
| `test_exit_maintenance_rejected_outside_maintenance` | `tests/unit/test_maintenance.py` | unitário | PRONTA, PREPARANDO e AGUARDANDO_LIMPEZA lançam `EstadoInvalidoError` | 2.2 |
| `test_limpeza_pendente_boundary` | `tests/unit/test_maintenance.py` | unitário | 29 → falso; 30 → verdadeiro | Glossário |
| `test_maintenance_round_trip` | `tests/integration/test_maintenance_api.py` | integração | com token: ENTRAR → 200 `{"estado":"MANUTENCAO"}`; SAIR → `{"estado":"PRONTA"}`; `GET /status` confirma cada passo | 1.1, 2.1, 4.1 |
| `test_exit_with_pending_cleaning_api` | `tests/integration/test_maintenance_api.py` | integração | contador 30 gravado pela unidade de trabalho, ENTRAR e SAIR → `{"estado":"AGUARDANDO_LIMPEZA"}` | 2.1 |
| `test_maintenance_invalid_transitions_api` | `tests/integration/test_maintenance_api.py` | integração | ENTRAR duas vezes e SAIR em PRONTA → 409 `ESTADO_INVALIDO`; estado inalterado | 1.2, 2.2 |
| `test_enter_maintenance_concludes_due_preparation_first` | `tests/integration/test_maintenance_api.py` | integração | pedido em preparo: ENTRAR em previsão − 1 s → 409; em previsão exata → 200, pedido CONCLUIDO, contador + 1 | 1.3 |
| `test_maintenance_requires_token` | `tests/integration/test_maintenance_api.py` | integração | sem token e com token expirado (relógio + 1 h) → 401 `NAO_AUTORIZADO` com `WWW-Authenticate: Bearer`; estado inalterado | 3.1 |
| `test_maintenance_validation_errors` | `tests/integration/test_maintenance_api.py` | integração | `acao` ausente, `1` e `"LIMPAR"` → 400 com `CAMPO_OBRIGATORIO`, `TIPO_INVALIDO` e `VALOR_INVALIDO` | 3.2 |
| `test_openapi_documents_maintenance` | `tests/integration/test_maintenance_api.py` | integração | `/openapi.json` tem a rota com `bearerAuth` e 200, 400, 401 e 409 | 4.2 |

## Riscos
| Risco | Mitigação |
|---|---|
| Depende de [P12] parte 2 (C-06) e de [P10] (corpo de C-07 para o teste de preparo vencido) | Código contra contrato; `test_enter_maintenance_concludes_due_preparation_first` entra quando a [P10] estiver mesclada |
| Pydantic pode classificar o enum inválido com outro tipo de erro | O mapeamento da #18 manda tipos desconhecidos para `VALOR_INVALIDO`; o teste fixa o resultado |

## Desvios da implementação (30/11/2026)
1. **`acao` com tipo errado** (`1`) gera `motivo` `VALOR_INVALIDO`, não `TIPO_INVALIDO`: o Pydantic classifica como erro de enum, e o mapeamento da #18 manda tipos não listados para `VALOR_INVALIDO`. O teste fixa esse resultado.
2. **Nome do esquema de segurança no OpenAPI gerado:** `HTTPBearer` (nome padrão do FastAPI); o contrato escrito à mão usa `bearerAuth`. A comparação dos dois fica na #21.
