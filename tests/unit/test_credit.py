"""RN01, D-4a, D-4b, D-Q7 (#7): denominações, estado e limite do crédito."""

from dataclasses import replace

import pytest

from maquina_cafe.domain.credit import (
    DENOMINACOES_CENTAVOS,
    LIMITE_CREDITO_CENTAVOS,
    MENSAGEM_DENOMINACAO,
    devolver_troco,
    inserir_credito,
)
from maquina_cafe.domain.errors import (
    DadosInvalidosError,
    LimiteCreditoExcedidoError,
    LimpezaPendenteError,
    MaquinaEmManutencaoError,
    MaquinaOcupadaError,
)
from maquina_cafe.domain.machine import MAQUINA_INICIAL, EstadoMaquina


def com(credito: int = 0, estado: EstadoMaquina = EstadoMaquina.PRONTA):
    return replace(MAQUINA_INICIAL, credito_centavos=credito, estado=estado)


@pytest.mark.parametrize("valor", sorted(DENOMINACOES_CENTAVOS))
def test_accepted_denominations(valor):
    """Cada valor do RN01, a partir de saldo 0 em PRONTA, vira o saldo."""
    assert inserir_credito(com(), valor) == com(valor)
    assert sorted(DENOMINACOES_CENTAVOS) == [50, 100, 200, 500, 1000, 2000]


@pytest.mark.parametrize("valor", [1, 25, 49, 51, 300, 5000, 0, -50])
def test_rejected_denominations(valor):
    """Valor fora das seis denominações: 400 DADOS_INVALIDOS com os valores aceitos."""
    maquina = com(100)
    with pytest.raises(DadosInvalidosError) as erro:
        inserir_credito(maquina, valor)
    esperado = (
        "Valor não aceito. Valores aceitos: "
        "R$ 0,50, R$ 1,00, R$ 2,00, R$ 5,00, R$ 10,00 e R$ 20,00."
    )
    assert erro.value.mensagem == MENSAGEM_DENOMINACAO == esperado
    assert maquina == com(100)


def test_credit_limit_boundaries():
    """Exatamente R$ 50,00 é aceito; 1 centavo acima, recusado inteiro (D-4b, D-Q7)."""
    assert LIMITE_CREDITO_CENTAVOS == 5000
    assert inserir_credito(com(4950), 50) == com(5000)
    assert inserir_credito(com(3000), 2000) == com(5000)
    for saldo, valor in [(5000, 50), (3100, 2000), (4999, 50)]:
        with pytest.raises(LimiteCreditoExcedidoError):
            inserir_credito(com(saldo), valor)


@pytest.mark.parametrize(
    ("estado", "erro"),
    [
        (EstadoMaquina.PREPARANDO, MaquinaOcupadaError),
        (EstadoMaquina.MANUTENCAO, MaquinaEmManutencaoError),
        (EstadoMaquina.AGUARDANDO_LIMPEZA, LimpezaPendenteError),
    ],
)
def test_credit_rejected_outside_pronta(estado, erro):
    """D-4a: crédito só em PRONTA, com os códigos de POST /pedidos no mesmo estado."""
    with pytest.raises(erro):
        inserir_credito(com(0, estado), 100)


def test_credit_check_order():
    """ADR 0003 item 6: denominação → estado → limite."""
    with pytest.raises(DadosInvalidosError):
        inserir_credito(com(0, EstadoMaquina.PREPARANDO), 25)
    with pytest.raises(MaquinaEmManutencaoError):
        inserir_credito(com(5000, EstadoMaquina.MANUTENCAO), 2000)


@pytest.mark.parametrize("estado", list(EstadoMaquina))
def test_devolver_troco_in_any_state(estado):
    """RN06: em qualquer estado, devolve o crédito e zera; estado e contador iguais."""
    maquina = replace(com(350, estado), preparos_desde_limpeza=7)
    assert devolver_troco(maquina) == (350, replace(maquina, credito_centavos=0))
