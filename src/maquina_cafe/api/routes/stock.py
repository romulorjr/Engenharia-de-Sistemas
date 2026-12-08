"""Estoque do operador: ``GET /operador/estoque`` (#6). Exige o token do operador."""

from typing import Annotated

from fastapi import APIRouter, Depends

from maquina_cafe.api.dependencies import Operador, get_clock, get_unit_of_work_factory
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.domain.stock import ItemEstoque
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.stock import EstoqueService, NivelReservatorio
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory

router = APIRouter(prefix="/operador", tags=["operador"])


def get_estoque_service(
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> EstoqueService:
    return EstoqueService(fabrica, clock)


Servico = Annotated[EstoqueService, Depends(get_estoque_service)]


class ReservatorioResponse(ApiModel):
    item: ItemEstoque
    atual: int
    capacidade: int
    nivel_baixo: bool

    @classmethod
    def de(cls, nivel: NivelReservatorio) -> "ReservatorioResponse":
        return cls(
            item=nivel.item,
            atual=nivel.atual,
            capacidade=nivel.capacidade,
            nivel_baixo=nivel.nivel_baixo,
        )


class EstoqueResponse(ApiModel):
    reservatorios: list[ReservatorioResponse]


@router.get(
    "/estoque",
    response_model=EstoqueResponse,
    summary="Níveis de cada reservatório e alertas de nível baixo",
    description=(
        "`nivelBaixo` é verdadeiro só estritamente abaixo do limiar do EST01 (água 400 ml, café "
        "100 g, leite 200 ml, chocolate 80 g, açúcar 60 g, copos 10)."
    ),
    responses=error_responses("NAO_AUTORIZADO"),
)
def consultar_estoque(_operador: Operador, servico: Servico) -> EstoqueResponse:
    return EstoqueResponse(reservatorios=[ReservatorioResponse.de(n) for n in servico.consultar()])
