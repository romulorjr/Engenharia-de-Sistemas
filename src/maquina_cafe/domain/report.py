"""Relatório de vendas por período (RN12, D-4c, D-Q6; #17).

Contam só pedidos CONCLUIDO, pelo instante de conclusão e pelo preço cobrado; os dois
limites do período são inclusivos.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from maquina_cafe.domain.catalog import CARDAPIO
from maquina_cafe.domain.errors import DadosInvalidosError
from maquina_cafe.domain.order import Pedido, StatusPedido


@dataclass(frozen=True)
class VendaBebida:
    produto_id: int
    produto: str
    quantidade: int
    faturamento_centavos: int


@dataclass(frozen=True)
class Relatorio:
    inicio: datetime
    fim: datetime
    quantidade_total: int
    faturamento_total_centavos: int
    por_bebida: tuple[VendaBebida, ...]


def validar_periodo(inicio: datetime, fim: datetime) -> None:
    """D-Q6: ``from`` posterior a ``to`` é 400 ``DADOS_INVALIDOS``."""
    if inicio > fim:
        raise DadosInvalidosError("O parâmetro 'from' deve ser anterior ou igual a 'to'.")


def gerar_relatorio(inicio: datetime, fim: datetime, pedidos: Iterable[Pedido]) -> Relatorio:
    """Soma quantidade e faturamento, total e por bebida (só bebidas vendidas, em ordem de id)."""
    validar_periodo(inicio, fim)
    vendidos = [
        p for p in pedidos if p.status is StatusPedido.CONCLUIDO and inicio <= p.concluido_em <= fim
    ]
    quantidade = Counter(p.produto_id for p in vendidos)
    faturamento: Counter[int] = Counter()
    for pedido in vendidos:
        faturamento[pedido.produto_id] += pedido.preco_centavos
    por_bebida = tuple(
        VendaBebida(r.id, r.nome, quantidade[r.id], faturamento[r.id])
        for r in CARDAPIO
        if quantidade[r.id]
    )
    return Relatorio(inicio, fim, len(vendidos), sum(faturamento.values()), por_bebida)
