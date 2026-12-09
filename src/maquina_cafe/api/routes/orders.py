"""Rotas de pedidos: ``POST /pedidos`` (#9), ``GET /pedidos/{id}`` (#10) e o cancelamento (#11)."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from pydantic import Field, StrictInt

from maquina_cafe.api.dependencies import get_clock, get_unit_of_work_factory
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.money import ReaisSaida
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.api.time import format_instant
from maquina_cafe.domain.order import StatusPedido
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.orders import PedidoService
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory

router = APIRouter(tags=["cliente"])


def get_pedido_service(
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> PedidoService:
    return PedidoService(fabrica, clock)


Servico = Annotated[PedidoService, Depends(get_pedido_service)]


class PedidoRequest(ApiModel):
    produto_id: StrictInt = Field(examples=[4])
    acucar: StrictInt = Field(ge=0, le=3, description="Porções de 5 g, sem custo.", examples=[2])


class PedidoCriadoResponse(ApiModel):
    id: int
    produto: str
    acucar: int
    status: StatusPedido
    preco: ReaisSaida
    credito_restante: ReaisSaida
    previsao_termino: str = Field(examples=["2026-11-30T14:00:12-03:00"])


class PedidoResponse(ApiModel):
    id: int
    produto: str
    acucar: int
    status: StatusPedido
    preco: ReaisSaida
    previsao_termino: str = Field(examples=["2026-11-30T14:00:12-03:00"])


class CancelamentoResponse(ApiModel):
    id: int
    status: StatusPedido
    valor_devolvido: ReaisSaida = Field(description="Preço restituído ao crédito (não é troco).")
    credito: ReaisSaida


@router.post(
    "/pedidos",
    status_code=status.HTTP_201_CREATED,
    response_model=PedidoCriadoResponse,
    summary="Cria pedido (produto e porções de açúcar)",
    description=(
        "Aceita só com a máquina PRONTA, crédito que cubra o preço e estoque de todos os "
        "ingredientes, do açúcar escolhido (5 g por porção) e de 1 copo (RN02). Preço e "
        "ingredientes saem na mesma transação; o pedido nasce EM_PREPARO e a máquina passa "
        "a PREPARANDO (RN03, RN04). Ordem das verificações: formato e açúcar (400), bebida "
        "(404), estado (409/503), crédito (402), estoque (409)."
    ),
    responses=error_responses(
        "DADOS_INVALIDOS",
        "PRODUTO_NAO_ENCONTRADO",
        "MAQUINA_OCUPADA",
        "MAQUINA_EM_MANUTENCAO",
        "LIMPEZA_PENDENTE",
        "CREDITO_INSUFICIENTE",
        "ESTOQUE_INSUFICIENTE",
    ),
)
def criar_pedido(dados: PedidoRequest, servico: Servico) -> PedidoCriadoResponse:
    criado = servico.criar(dados.produto_id, dados.acucar)
    pedido = criado.pedido
    return PedidoCriadoResponse(
        id=pedido.id,
        produto=criado.produto,
        acucar=pedido.acucar,
        status=pedido.status,
        preco=pedido.preco_centavos,
        credito_restante=criado.credito_restante_centavos,
        previsao_termino=format_instant(pedido.previsao_termino),
    )


@router.get(
    "/pedidos/{id}",
    response_model=PedidoResponse,
    summary="Consulta pedido e seu status",
    description=(
        "O status é calculado na consulta: a partir da previsão de término, o pedido aparece "
        "CONCLUIDO, e a conclusão é contada uma única vez (RN04)."
    ),
    responses=error_responses("DADOS_INVALIDOS", "PEDIDO_NAO_ENCONTRADO"),
)
def consultar_pedido(id: int, servico: Servico) -> PedidoResponse:
    consultado = servico.consultar(id)
    pedido = consultado.pedido
    return PedidoResponse(
        id=pedido.id,
        produto=consultado.produto,
        acucar=pedido.acucar,
        status=pedido.status,
        preco=pedido.preco_centavos,
        previsao_termino=format_instant(pedido.previsao_termino),
    )


@router.post(
    "/pedidos/{id}/cancelar",
    response_model=CancelamentoResponse,
    summary="Cancela pedido em preparo",
    description=(
        "Só pedido EM_PREPARO (RN05). O preço cobrado volta ao crédito; os ingredientes já "
        "consumidos não voltam ao estoque. A máquina volta a PRONTA. `valorDevolvido` é o "
        "valor restituído ao crédito, não troco em dinheiro. Pedido já concluído (inclusive "
        "no instante da previsão) ou já cancelado: 409 PEDIDO_NAO_CANCELAVEL (D-Q8)."
    ),
    responses=error_responses("DADOS_INVALIDOS", "PEDIDO_NAO_ENCONTRADO", "PEDIDO_NAO_CANCELAVEL"),
)
def cancelar_pedido(id: int, servico: Servico) -> CancelamentoResponse:
    cancelado = servico.cancelar(id)
    return CancelamentoResponse(
        id=cancelado.pedido.id,
        status=cancelado.pedido.status,
        valor_devolvido=cancelado.valor_devolvido_centavos,
        credito=cancelado.credito_centavos,
    )
