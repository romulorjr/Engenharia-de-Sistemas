"""``GET /produtos`` (#5) e ``PUT /operador/produtos/{id}/preco`` (#16)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from maquina_cafe.api.dependencies import Operador, get_unit_of_work_factory
from maquina_cafe.api.errors import error_responses
from maquina_cafe.api.money import ReaisEntrada, ReaisSaida
from maquina_cafe.api.schemas import ApiModel
from maquina_cafe.services.catalog import CardapioService, ItemCardapio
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

    @classmethod
    def de(cls, item: ItemCardapio) -> "ProdutoResponse":
        return cls(
            id=item.id,
            nome=item.nome,
            preco=item.preco_centavos,
            tempo_preparo_segundos=item.tempo_preparo_s,
            disponivel=item.disponivel,
        )


class PrecoRequest(ApiModel):
    preco: ReaisEntrada


@router.get(
    "/produtos",
    response_model=list[ProdutoResponse],
    summary="Cardápio com preço, tempo de preparo e disponibilidade",
    description=DESCRICAO,
)
def listar_produtos(
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
) -> list[ProdutoResponse]:
    return [ProdutoResponse.de(item) for item in CardapioService(fabrica).listar()]


@router.put(
    "/operador/produtos/{id}/preco",
    response_model=ProdutoResponse,
    tags=["operador"],
    summary="Altera o preço de uma bebida",
    description=(
        "Preço maior que zero, com até duas casas (RN10, D-4e); sem restrição de estado (D-4f). "
        "Pedidos já aceitos mantêm o preço cobrado (D-4b)."
    ),
    responses=error_responses("DADOS_INVALIDOS", "NAO_AUTORIZADO", "PRODUTO_NAO_ENCONTRADO"),
)
def alterar_preco(
    _operador: Operador,
    id: int,
    dados: PrecoRequest,
    fabrica: Annotated[UnitOfWorkFactory, Depends(get_unit_of_work_factory)],
) -> ProdutoResponse:
    return ProdutoResponse.de(CardapioService(fabrica).alterar_preco(id, dados.preco))
