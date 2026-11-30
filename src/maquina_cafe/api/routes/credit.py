"""``POST /credito``, ``POST /troco`` e ``GET /status`` (#7, #8; RN01, RN06, D-4a, D-4b, D-Q7)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from maquina_cafe.api.dependencies import get_clock, get_unit_of_work_factory
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.money import ReaisEntrada, ReaisSaida
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.credit import CreditoService
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory

router = APIRouter(tags=["cliente"])


def get_credito_service(
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> CreditoService:
    return CreditoService(fabrica, clock)


Servico = Annotated[CreditoService, Depends(get_credito_service)]


class CreditoRequest(ApiModel):
    valor: ReaisEntrada


class CreditoResponse(ApiModel):
    credito: ReaisSaida


class TrocoResponse(ApiModel):
    valor_devolvido: ReaisSaida
    credito: ReaisSaida


class StatusResponse(ApiModel):
    estado: EstadoMaquina
    credito: ReaisSaida


@router.post(
    "/credito",
    response_model=CreditoResponse,
    summary="Insere valor de crédito",
    description=(
        "Valores aceitos (RN01): 0.50, 1.00, 2.00, 5.00, 10.00 e 20.00. Só com a máquina "
        "PRONTA (D-4a). Uma inserção que levaria o saldo acima de 50.00 é recusada inteira e "
        "o saldo não muda (D-4b, D-Q7). Ordem das verificações: formato e denominação (400), "
        "estado (409/503), limite (400)."
    ),
    responses=error_responses(
        "DADOS_INVALIDOS",
        "LIMITE_CREDITO_EXCEDIDO",
        "MAQUINA_OCUPADA",
        "MAQUINA_EM_MANUTENCAO",
        "LIMPEZA_PENDENTE",
    ),
)
def inserir_credito(dados: CreditoRequest, servico: Servico) -> CreditoResponse:
    return CreditoResponse(credito=servico.inserir(dados.valor))


@router.post(
    "/troco",
    response_model=TrocoResponse,
    summary="Devolve todo o crédito restante",
    description="Devolve todo o saldo e o zera, em qualquer estado da máquina (RN06).",
)
def devolver_troco(servico: Servico) -> TrocoResponse:
    troco = servico.devolver_troco()
    return TrocoResponse(
        valor_devolvido=troco.valor_devolvido_centavos, credito=troco.credito_centavos
    )


@router.get(
    "/status",
    response_model=StatusResponse,
    summary="Estado da máquina e crédito atual",
    description="Estado depois de concluir um preparo já vencido (ADR 0003 item 5).",
)
def consultar_status(servico: Servico) -> StatusResponse:
    status = servico.status()
    return StatusResponse(estado=status.estado, credito=status.credito_centavos)
