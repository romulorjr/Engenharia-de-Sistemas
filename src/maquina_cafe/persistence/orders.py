"""Repository dos pedidos (#9, contrato C-11). Não faz commit.

O banco guarda instantes em UTC sem fuso; o domínio usa ``datetime`` com fuso. A
conversão fica aqui, nos dois sentidos.
"""

from dataclasses import replace
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from maquina_cafe.domain.order import Pedido, StatusPedido
from maquina_cafe.persistence.models import PedidoModel


def para_banco(instante: datetime | None) -> datetime | None:
    if instante is None:
        return None
    if instante.utcoffset() is None:
        raise ValueError("Instantes gravados precisam ter fuso.")
    return instante.astimezone(UTC).replace(tzinfo=None)


def do_banco(instante: datetime | None) -> datetime | None:
    return None if instante is None else instante.replace(tzinfo=UTC)


def _para_dominio(linha: PedidoModel) -> Pedido:
    return Pedido(
        id=linha.id,
        produto_id=linha.produto_id,
        acucar=linha.acucar,
        preco_centavos=linha.preco_centavos,
        status=StatusPedido(linha.status),
        criado_em=do_banco(linha.criado_em),
        previsao_termino=do_banco(linha.previsao_termino),
        concluido_em=do_banco(linha.concluido_em),
        cancelado_em=do_banco(linha.cancelado_em),
    )


class SqlAlchemyPedidoRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, pedido: Pedido) -> Pedido:
        linha = PedidoModel(
            produto_id=pedido.produto_id,
            acucar=pedido.acucar,
            preco_centavos=pedido.preco_centavos,
            status=pedido.status.value,
            criado_em=para_banco(pedido.criado_em),
            previsao_termino=para_banco(pedido.previsao_termino),
            concluido_em=para_banco(pedido.concluido_em),
            cancelado_em=para_banco(pedido.cancelado_em),
        )
        self._session.add(linha)
        self._session.flush()
        return replace(pedido, id=linha.id)

    def get(self, pedido_id: int) -> Pedido | None:
        linha = self._session.get(PedidoModel, pedido_id)
        return None if linha is None else _para_dominio(linha)

    def get_em_preparo(self) -> Pedido | None:
        consulta = select(PedidoModel).where(PedidoModel.status == StatusPedido.EM_PREPARO.value)
        linha = self._session.scalars(consulta).one_or_none()
        return None if linha is None else _para_dominio(linha)

    def save(self, pedido: Pedido) -> None:
        linha = self._session.get(PedidoModel, pedido.id) if pedido.id is not None else None
        if linha is None:
            raise ValueError(f"Pedido não gravado: {pedido.id}.")
        linha.status = pedido.status.value
        linha.concluido_em = para_banco(pedido.concluido_em)
        linha.cancelado_em = para_banco(pedido.cancelado_em)
        self._session.flush()

    def list_concluidos(self, inicio: datetime, fim: datetime) -> list[Pedido]:
        """Pedidos CONCLUIDO com ``concluido_em`` entre ``inicio`` e ``fim``, inclusive (#17)."""
        consulta = (
            select(PedidoModel)
            .where(PedidoModel.status == StatusPedido.CONCLUIDO.value)
            .where(PedidoModel.concluido_em.between(para_banco(inicio), para_banco(fim)))
            .order_by(PedidoModel.id)
        )
        return [_para_dominio(linha) for linha in self._session.scalars(consulta)]
