"""Cardápio com preço vigente e disponibilidade (#5, RN10, D-Q3; contrato C-08)."""

from dataclasses import dataclass

from maquina_cafe.domain.catalog import CARDAPIO, disponivel
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


@dataclass(frozen=True)
class ItemCardapio:
    id: int
    nome: str
    preco_centavos: int
    tempo_preparo_s: int
    disponivel: bool


class CardapioService:
    """Não depende do estado da máquina, então não chama ``atualizar_preparo`` (C-07)."""

    def __init__(self, uow_factory: UnitOfWorkFactory) -> None:
        self._uow_factory = uow_factory

    def listar(self) -> list[ItemCardapio]:
        """As cinco bebidas, em ordem de id, com preço e estoque lidos na mesma transação."""
        with self._uow_factory() as uow:
            precos = uow.precos.get_all()
            estoque = uow.estoque.get_all()
        return [
            ItemCardapio(r.id, r.nome, precos[r.id], r.tempo_preparo_s, disponivel(r, estoque))
            for r in CARDAPIO
        ]
