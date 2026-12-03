"""``GET /produtos``: cardápio com preço, tempo de preparo e disponibilidade (#5)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from maquina_cafe.api.dependencies import get_unit_of_work_factory
from maquina_cafe.api.money import ReaisSaida
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.services.catalog import CardapioService
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory

router = APIRouter(tags=["cliente"])

DESCRICAO = (
    "Lista as cinco bebidas do cardápio (CAT01), em ordem de id. Uma bebida tem "
    "`disponivel: true` quando há estoque para preparar ao menos uma unidade: água, café, "
    "leite, chocolate e açúcar exigidos pela receita de uma unidade e ao menos 1 copo "
    "(D-Q3, RN10). Nenhuma receita contém açúcar, então o açúcar exigido é 0 g; a "
    "quantidade escolhida pelo cliente é verificada no pedido (RN02). Crédito e estado da "
    "máquina não entram no cálculo; são verificados em POST /pedidos."
)


class ProdutoResponse(ApiModel):
    id: int
    nome: str
    preco: ReaisSaida
    tempo_preparo_segundos: int
    disponivel: bool


@router.get(
    "/produtos",
    response_model=list[ProdutoResponse],
    summary="Cardápio com preço, tempo de preparo e disponibilidade",
    description=DESCRICAO,
)
def listar_produtos(
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
) -> list[ProdutoResponse]:
    return [
        ProdutoResponse(
            id=item.id,
            nome=item.nome,
            preco=item.preco_centavos,
            tempo_preparo_segundos=item.tempo_preparo_s,
            disponivel=item.disponivel,
        )
        for item in CardapioService(fabrica).listar()
    ]
