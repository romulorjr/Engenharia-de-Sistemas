"""``POST /operador/manutencao`` (#13, RN08, D-4f). Exige o token do operador."""

from typing import Annotated

from fastapi import APIRouter, Depends

from maquina_cafe.api.dependencies import Operador, get_clock, get_unit_of_work_factory
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.maintenance import AcaoManutencao, ManutencaoService
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory

router = APIRouter(prefix="/operador", tags=["operador"])


class ManutencaoRequest(ApiModel):
    acao: AcaoManutencao


class EstadoResponse(ApiModel):
    estado: EstadoMaquina


@router.post(
    "/manutencao",
    response_model=EstadoResponse,
    summary="Entra ou sai do modo de manutenção",
    description=(
        "ENTRAR só de PRONTA ou AGUARDANDO_LIMPEZA; SAIR só de MANUTENCAO, para PRONTA ou, com "
        "30 ou mais preparos desde a última limpeza, AGUARDANDO_LIMPEZA (RN08). Transição "
        "inválida: 409 ESTADO_INVALIDO (D-4f). O token é verificado antes do corpo."
    ),
    responses=error_responses("DADOS_INVALIDOS", "NAO_AUTORIZADO", "ESTADO_INVALIDO"),
)
def manutencao(
    _operador: Operador,
    dados: ManutencaoRequest,
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> EstadoResponse:
    return EstadoResponse(estado=ManutencaoService(fabrica, clock).executar(dados.acao))
