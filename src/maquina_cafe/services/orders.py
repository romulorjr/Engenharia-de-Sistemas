"""Pedidos: aceitação atômica e consulta (RN02, RN03, RN04; ADR 0002; contratos C-11, C-13)."""

from dataclasses import dataclass

from maquina_cafe.domain.catalog import obter_receita
from maquina_cafe.domain.errors import PedidoNaoEncontradoError
from maquina_cafe.domain.order import Pedido, aceitar_pedido, cancelar_pedido
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.preparation import atualizar_preparo
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


@dataclass(frozen=True)
class PedidoCriado:
    pedido: Pedido
    produto: str
    credito_restante_centavos: int


@dataclass(frozen=True)
class PedidoConsultado:
    pedido: Pedido
    produto: str


@dataclass(frozen=True)
class PedidoCancelado:
    pedido: Pedido
    valor_devolvido_centavos: int
    credito_centavos: int


class PedidoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def criar(self, produto_id: int, porcoes_acucar: int) -> PedidoCriado:
        """Bebida (404) antes de tudo; depois, numa transação, estado, crédito, estoque e
        gravação de máquina, estoque e pedido. Qualquer falha desfaz tudo (ADR 0002)."""
        receita = obter_receita(produto_id)
        with self._uow_factory() as uow:
            agora = self._clock.now()
            maquina = atualizar_preparo(uow, agora)
            preco = uow.precos.get(produto_id)
            estoque = uow.estoque.get_all()
            aceite = aceitar_pedido(maquina, estoque, receita, porcoes_acucar, preco, agora)
            uow.maquina.save(aceite.maquina)
            for item, quantidade in aceite.estoque.items():
                if quantidade != estoque[item]:
                    uow.estoque.set(item, quantidade)
            pedido = uow.pedidos.add(aceite.pedido)
        return PedidoCriado(pedido, receita.nome, aceite.maquina.credito_centavos)

    def consultar(self, pedido_id: int) -> PedidoConsultado:
        """Pedido com o status atualizado (RN04); ``PedidoNaoEncontradoError`` se não existir."""
        with self._uow_factory() as uow:
            atualizar_preparo(uow, self._clock.now())
            pedido = uow.pedidos.get(pedido_id)
        if pedido is None:
            raise PedidoNaoEncontradoError()
        return PedidoConsultado(pedido, obter_receita(pedido.produto_id).nome)

    def cancelar(self, pedido_id: int) -> PedidoCancelado:
        """RN05 numa transação. O preparo vencido conclui antes, então cancelar no instante
        da previsão encontra o pedido CONCLUIDO (409, D-Q8)."""
        with self._uow_factory() as uow:
            agora = self._clock.now()
            maquina = atualizar_preparo(uow, agora)
            pedido = uow.pedidos.get(pedido_id)
            if pedido is None:
                raise PedidoNaoEncontradoError()
            resultado = cancelar_pedido(maquina, pedido, agora)
            uow.pedidos.save(resultado.pedido)
            uow.maquina.save(resultado.maquina)
        credito = resultado.maquina.credito_centavos
        return PedidoCancelado(resultado.pedido, pedido.preco_centavos, credito)
