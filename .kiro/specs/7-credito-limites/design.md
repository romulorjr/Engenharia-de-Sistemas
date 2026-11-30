# Design — [P07] Inserir crédito e validar limites (#7)

Requisitos: [requirements.md](requirements.md). Status: **rascunho para aprovação** (30/11/2026). Contratos: [docs/contratos/wave-2.md](../../../docs/contratos/wave-2.md).

## Visão geral
```mermaid
flowchart LR
  Route["api/routes/credit.py: POST /credito, GET /status"] --> Service["services/credit.py: CreditoService"]
  Service --> Prep["services/preparation.py: atualizar_preparo (esboço; corpo na P10)"]
  Service --> Domain["domain/credit.py: inserir_credito"]
  Domain --> Guard["domain/guards.py: exigir_pronta"]
  Service -->|uow.maquina| Uow["UnitOfWork (C-03)"]
```
Regra no domínio (função pura sobre `Maquina`), transação no serviço, HTTP na rota.

## Contratos
- **Publica C-09** (`DENOMINACOES_CENTAVOS`, `LIMITE_CREDITO_CENTAVOS`, `inserir_credito`, `exigir_pronta`), **C-15** (`CreditoService`, `StatusMaquina`, `POST /credito`, `GET /status`) e o **esboço de C-07** (`atualizar_preparo` que só lê a máquina).
- **Consome**: C-01 (`Maquina`, `EstadoMaquina`), C-03 (unidade de trabalho), C-04 (`ApiModel`, `ROUTERS`), C-05 (`Clock`, `get_clock`).

## Arquivos
```text
src/maquina_cafe/domain/credit.py          DENOMINACOES_CENTAVOS, LIMITE_CREDITO_CENTAVOS, inserir_credito
src/maquina_cafe/domain/guards.py          exigir_pronta
src/maquina_cafe/services/preparation.py   atualizar_preparo (esboço)
src/maquina_cafe/services/credit.py        StatusMaquina, CreditoService
src/maquina_cafe/api/routes/credit.py      CreditoRequest, CreditoResponse, StatusResponse, rotas
src/maquina_cafe/api/routes/__init__.py    + router em ROUTERS
tests/unit/test_credit.py
tests/unit/test_guards.py
tests/integration/test_credit_api.py
```

## Interfaces públicas
```python
# domain/credit.py
DENOMINACOES_CENTAVOS: frozenset[int] = frozenset({50, 100, 200, 500, 1000, 2000})
LIMITE_CREDITO_CENTAVOS = 5000


def inserir_credito(maquina: Maquina, valor_centavos: int) -> Maquina:
    """Devolve a máquina com o crédito somado. Ordem: denominação → estado → limite."""
    # DadosInvalidosError("Valor não aceito. Valores aceitos: R$ 0,50, R$ 1,00, R$ 2,00, R$ 5,00, R$ 10,00 e R$ 20,00.")
    # exigir_pronta(maquina.estado)
    # LimiteCreditoExcedidoError (mensagem padrão da #18)


# domain/guards.py
def exigir_pronta(estado: EstadoMaquina) -> None:
    """PREPARANDO → MaquinaOcupadaError; MANUTENCAO → MaquinaEmManutencaoError;
    AGUARDANDO_LIMPEZA → LimpezaPendenteError; PRONTA → nada."""


# services/preparation.py (esboço; a [P10] troca só o corpo)
def atualizar_preparo(uow: UnitOfWork, agora: datetime) -> Maquina:
    return uow.maquina.get()


# services/credit.py
@dataclass(frozen=True)
class StatusMaquina:
    estado: EstadoMaquina
    credito_centavos: int


class CreditoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None: ...
    def inserir(self, valor_centavos: int) -> int: ...      # saldo novo, em centavos
    def status(self) -> StatusMaquina: ...
```
- `inserir`: `with uow: maquina = atualizar_preparo(uow, clock.now()); nova = inserir_credito(maquina, valor); uow.maquina.save(nova)`. Exceção dentro do bloco → rollback (C-03).
- `status`: mesma unidade de trabalho com `atualizar_preparo`; grava se o preparo concluiu (a partir da [P10]).
- Regra de uso de C-07: **todo serviço que lê ou muda estado, crédito ou pedidos chama `atualizar_preparo` primeiro, na mesma unidade de trabalho.**

## Modelo de dados
Nenhuma mudança: usa `maquina.credito_centavos` da migração `0001`.

## Contrato HTTP
`POST /credito`, corpo `{"valor": 10.00}` (`CreditoRequest(ApiModel)`, `valor: ReaisEntrada`):

| Situação | HTTP | Corpo |
|---|---|---|
| Aceito | 200 | `{"credito": 10.00}` |
| Formato inválido (`"abc"`, `-1`, `10.005`, ausente) | 400 | `DADOS_INVALIDOS` com `detalhes` (`TIPO_INVALIDO`, `ABAIXO_DO_MINIMO`, `CASAS_DECIMAIS`, `CAMPO_OBRIGATORIO`) |
| Denominação não aceita (`0.25`, `3.00`, `50.00`) | 400 | `DADOS_INVALIDOS`, sem `detalhes` |
| PREPARANDO | 409 | `MAQUINA_OCUPADA` |
| MANUTENCAO | 503 | `MAQUINA_EM_MANUTENCAO` |
| AGUARDANDO_LIMPEZA | 503 | `LIMPEZA_PENDENTE` |
| Saldo passaria de R$ 50,00 | 400 | `LIMITE_CREDITO_EXCEDIDO` |

`GET /status` → 200 `{"estado": "PRONTA", "credito": 0.00}` (`StatusResponse`: `estado: EstadoMaquina`, `credito: ReaisSaida`).

Ambas as rotas declaram os erros com `error_responses(...)` (#18). A descrição de `POST /credito` lista os seis valores aceitos.

## Testes
| Teste | Arquivo | Tipo | Critério de aceite (uma linha) | Req. |
|---|---|---|---|---|
| `test_accepted_denominations` | `tests/unit/test_credit.py` | unitário | cada um dos seis valores, a partir de saldo 0 em PRONTA, devolve a máquina com esse saldo | 1.1 |
| `test_rejected_denominations` | `tests/unit/test_credit.py` | unitário | 1, 25, 49, 51, 300 e 5000 centavos lançam `DadosInvalidosError` e a máquina de entrada não muda | 1.3 |
| `test_credit_limit_boundaries` | `tests/unit/test_credit.py` | unitário | 4950 + 50 = 5000 aceito; 5000 + 50 e 3100 + 2000 lançam `LimiteCreditoExcedidoError` | 3.1, 3.2 |
| `test_credit_rejected_outside_pronta` | `tests/unit/test_credit.py` | unitário | PREPARANDO, MANUTENCAO e AGUARDANDO_LIMPEZA lançam `MaquinaOcupadaError`, `MaquinaEmManutencaoError` e `LimpezaPendenteError` | 2.2 |
| `test_credit_check_order` | `tests/unit/test_credit.py` | unitário | denominação inválida em PREPARANDO → `DadosInvalidosError`; acima do limite em MANUTENCAO → `MaquinaEmManutencaoError` | 3.3 |
| `test_exigir_pronta` | `tests/unit/test_guards.py` | unitário | PRONTA passa; cada um dos outros três estados lança a exceção da tabela do ADR 0003 | 2.2 |
| `test_post_credito_accumulates` | `tests/integration/test_credit_api.py` | integração | 10.00 → 200 `{"credito":10.00}` (corpo bruto); depois 5.00 → `{"credito":15.00}` | 1.1, 4.1 |
| `test_credit_survives_restart` | `tests/integration/test_credit_api.py` | integração | depois de inserir 2.00, uma aplicação nova no mesmo banco mostra `"credito":2.00` em `GET /status` | 4.2 |
| `test_post_credito_validation_errors` | `tests/integration/test_credit_api.py` | integração | `"abc"`, `-1`, `10.005` e corpo vazio → 400 `DADOS_INVALIDOS` com o `motivo` esperado; saldo inalterado | 1.2 |
| `test_post_credito_denomination_error` | `tests/integration/test_credit_api.py` | integração | `0.25` → 400 `DADOS_INVALIDOS` sem `detalhes`, mensagem com os valores aceitos, saldo inalterado | 1.3 |
| `test_post_credito_state_errors` | `tests/integration/test_credit_api.py` | integração | com o estado gravado pela unidade de trabalho: 409 `MAQUINA_OCUPADA`, 503 `MAQUINA_EM_MANUTENCAO`, 503 `LIMPEZA_PENDENTE`; saldo inalterado | 2.2 |
| `test_post_credito_limit_error` | `tests/integration/test_credit_api.py` | integração | saldo 45.00 + 10.00 → 400 `LIMITE_CREDITO_EXCEDIDO`; `GET /status` continua 45.00; 45.00 + 5.00 → 50.00 | 3.1, 3.2 |
| `test_get_status_initial` | `tests/integration/test_credit_api.py` | integração | máquina nova → 200 com corpo bruto `{"estado":"PRONTA","credito":0.00}` | 5.1 |
| `test_openapi_documents_credit_and_status` | `tests/integration/test_credit_api.py` | integração | `/openapi.json` tem as duas rotas; `POST /credito` declara 400, 409 e 503 e cita os seis valores | 6.1 |

## Riscos
| Risco | Mitigação |
|---|---|
| Rota `GET /status` sem dona no plano | Atribuída a esta issue (proposta de 29/11); confirmação pendente do responsável, registrada no CONTEXT |
| Esboço de `atualizar_preparo` e corpo da [P10] no mesmo arquivo | A [P10] troca só o corpo; assinatura fixa em C-07 |
| [P08] acrescenta `devolver_troco` ao `CreditoService` | Método novo no fim da classe, sem mudar os existentes (C-15) |
