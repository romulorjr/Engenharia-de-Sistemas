"""D-4a, ADR 0003 (#7): guarda das operações do cliente por estado."""

import pytest

from maquina_cafe.api.errors import ERROR_MAP
from maquina_cafe.domain.errors import (
    LimpezaPendenteError,
    MaquinaEmManutencaoError,
    MaquinaOcupadaError,
)
from maquina_cafe.domain.guards import exigir_pronta
from maquina_cafe.domain.machine import EstadoMaquina


def test_exigir_pronta_accepts_pronta():
    assert exigir_pronta(EstadoMaquina.PRONTA) is None


@pytest.mark.parametrize(
    ("estado", "erro", "codigo_http"),
    [
        (EstadoMaquina.PREPARANDO, MaquinaOcupadaError, 409),
        (EstadoMaquina.MANUTENCAO, MaquinaEmManutencaoError, 503),
        (EstadoMaquina.AGUARDANDO_LIMPEZA, LimpezaPendenteError, 503),
    ],
)
def test_exigir_pronta(estado, erro, codigo_http):
    """Cada estado fora de PRONTA lança a exceção da tabela do ADR 0003."""
    with pytest.raises(erro):
        exigir_pronta(estado)
    assert ERROR_MAP[erro][0] == codigo_http
