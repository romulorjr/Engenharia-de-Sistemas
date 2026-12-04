"""Crédito do cliente (RN01, D-4a, D-4b, D-Q7; contrato C-09). Valores em centavos."""

from dataclasses import replace

from maquina_cafe.domain.errors import DadosInvalidosError, LimiteCreditoExcedidoError
from maquina_cafe.domain.guards import exigir_pronta
from maquina_cafe.domain.machine import Maquina
from maquina_cafe.domain.money import format_brl

DENOMINACOES_CENTAVOS: frozenset[int] = frozenset({50, 100, 200, 500, 1000, 2000})
"""Valores aceitos pelo RN01: R$ 0,50, 1,00, 2,00, 5,00, 10,00 e 20,00."""

LIMITE_CREDITO_CENTAVOS = 5000
"""O crédito acumulado não passa de R$ 50,00 (RN01)."""

_ACEITOS = [format_brl(valor) for valor in sorted(DENOMINACOES_CENTAVOS)]
MENSAGEM_DENOMINACAO = (
    f"Valor não aceito. Valores aceitos: {', '.join(_ACEITOS[:-1])} e {_ACEITOS[-1]}."
)


def inserir_credito(maquina: Maquina, valor_centavos: int) -> Maquina:
    """Máquina com o crédito somado. Ordem do ADR 0003: denominação → estado → limite.

    Recusa inteira, sem aceitação parcial (D-4b): a máquina recebida não muda.
    """
    if valor_centavos not in DENOMINACOES_CENTAVOS:
        raise DadosInvalidosError(MENSAGEM_DENOMINACAO)
    exigir_pronta(maquina.estado)
    novo = maquina.credito_centavos + valor_centavos
    if novo > LIMITE_CREDITO_CENTAVOS:
        raise LimiteCreditoExcedidoError()
    return replace(maquina, credito_centavos=novo)


def devolver_troco(maquina: Maquina) -> tuple[int, Maquina]:
    """RN06: devolve todo o crédito, em qualquer estado. ``(valor devolvido, máquina zerada)``."""
    return maquina.credito_centavos, replace(maquina, credito_centavos=0)
