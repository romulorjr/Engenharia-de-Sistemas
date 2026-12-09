"""``GET /operador/relatorio`` (#17, RN12, D-4c, D-Q6). Exige o token do operador."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BeforeValidator, Field, WithJsonSchema

from maquina_cafe.api.dependencies import Operador, get_clock, get_unit_of_work_factory
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.money import ReaisSaida
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.api.time import format_instant, parse_instant
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.report import RelatorioService
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory

router = APIRouter(prefix="/operador", tags=["operador"])

# Não usa ``format: date-time``: o RFC 3339 exige fuso, e aqui o fuso é opcional (D-Q6).
Instante = Annotated[
    datetime,
    BeforeValidator(parse_instant),
    WithJsonSchema(
        {
            "type": "string",
            "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?(Z|[+-]\d{2}:\d{2})?$",
            "examples": ["2026-11-01T00:00:00", "2026-11-01T03:00:00Z"],
        }
    ),
]
_FORMATO = "ISO 8601 com data e hora, inclusivo; sem fuso = America/Sao_Paulo (-03:00)."


class VendaResponse(ApiModel):
    produto_id: int
    produto: str
    quantidade: int
    faturamento: ReaisSaida


class RelatorioResponse(ApiModel):
    inicio: str = Field(alias="from", description="Início efetivo, com o fuso aplicado.")
    fim: str = Field(alias="to", description="Fim efetivo, com o fuso aplicado.")
    quantidade_total: int
    faturamento_total: ReaisSaida
    por_bebida: list[VendaResponse]


@router.get(
    "/relatorio",
    response_model=RelatorioResponse,
    summary="Vendas e faturamento por período",
    description=(
        "Quantidade vendida e faturamento, total e por bebida, no período [from, to], com os "
        "dois limites inclusivos (RN12, D-4c, D-Q6). Contam apenas pedidos CONCLUIDO, pelo "
        "instante de conclusão e pelo preço cobrado; EM_PREPARO e CANCELADO ficam de fora. "
        "Sem fuso, o valor é interpretado em America/Sao_Paulo (UTC-03:00); `Z` e "
        "deslocamentos explícitos são aceitos. Data sem hora, valor inválido, parâmetro "
        "ausente ou `from` posterior a `to`: 400 DADOS_INVALIDOS."
    ),
    responses=error_responses("DADOS_INVALIDOS", "NAO_AUTORIZADO"),
)
def relatorio(
    _operador: Operador,
    inicio: Annotated[Instante, Query(alias="from", description=_FORMATO)],
    fim: Annotated[Instante, Query(alias="to", description=_FORMATO)],
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> RelatorioResponse:
    gerado = RelatorioService(fabrica, clock).gerar(inicio, fim)
    return RelatorioResponse(
        inicio=format_instant(gerado.inicio),
        fim=format_instant(gerado.fim),
        quantidade_total=gerado.quantidade_total,
        faturamento_total=gerado.faturamento_total_centavos,
        por_bebida=[
            VendaResponse(
                produto_id=v.produto_id,
                produto=v.produto,
                quantidade=v.quantidade,
                faturamento=v.faturamento_centavos,
            )
            for v in gerado.por_bebida
        ],
    )
