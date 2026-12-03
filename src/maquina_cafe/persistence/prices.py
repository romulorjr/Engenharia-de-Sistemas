"""Repository dos preços (#5, RN10, contrato C-08). Não faz commit."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from maquina_cafe.domain.catalog import CARDAPIO
from maquina_cafe.domain.errors import ProdutoNaoEncontradoError
from maquina_cafe.persistence.models import PrecoModel
from maquina_cafe.persistence.repositories import MissingSeedError


class SqlAlchemyPrecoRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, produto_id: int) -> int:
        """Preço em centavos; ``ProdutoNaoEncontradoError`` se não houver linha."""
        linha = self._session.get(PrecoModel, produto_id)
        if linha is None:
            raise ProdutoNaoEncontradoError()
        return linha.preco_centavos

    def get_all(self) -> dict[int, int]:
        """Preços das cinco bebidas, na ordem do cardápio."""
        linhas = self._session.scalars(select(PrecoModel))
        por_id = {linha.produto_id: linha.preco_centavos for linha in linhas}
        faltando = [str(r.id) for r in CARDAPIO if r.id not in por_id]
        if faltando:
            raise MissingSeedError(f"Preços ausentes: {', '.join(faltando)}.")
        return {r.id: por_id[r.id] for r in CARDAPIO}

    def set(self, produto_id: int, preco_centavos: int) -> None:
        linha = self._session.get(PrecoModel, produto_id)
        if linha is None:
            raise ProdutoNaoEncontradoError()
        linha.preco_centavos = preco_centavos
