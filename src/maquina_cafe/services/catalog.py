"""Cardápio com preço vigente, disponibilidade e alteração de preço (#5, #16; RN10, D-Q3)."""

from dataclasses import dataclass

from maquina_cafe.domain.catalog import CARDAPIO, disponivel, obter_receita, validar_preco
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

    def alterar_preco(self, produto_id: int, preco_centavos: int) -> ItemCardapio:
        """RN10, em qualquer estado (D-4f). Pedidos já aceitos guardam o preço cobrado (D-4b)."""
        receita = obter_receita(produto_id)
        validar_preco(preco_centavos)
        with self._uow_factory() as uow:
            uow.precos.set(produto_id, preco_centavos)
            estoque = uow.estoque.get_all()
        r = receita
        return ItemCardapio(r.id, r.nome, preco_centavos, r.tempo_preparo_s, disponivel(r, estoque))
