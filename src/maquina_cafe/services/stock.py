"""Estoque visto e reposto pelo operador (EST01, RN09; #6 e #14)."""

from dataclasses import dataclass

from maquina_cafe.domain.refill import reabastecer
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque, nivel_baixo
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.preparation import atualizar_preparo
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


@dataclass(frozen=True)
class NivelReservatorio:
    item: ItemEstoque
    atual: int
    capacidade: int
    nivel_baixo: bool


def nivel(item: ItemEstoque, atual: int) -> NivelReservatorio:
    return NivelReservatorio(item, atual, CAPACIDADES[item], nivel_baixo(item, atual))


class EstoqueService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def consultar(self) -> list[NivelReservatorio]:
        """Os seis reservatórios na ordem do EST01; não depende do estado da máquina."""
        with self._uow_factory() as uow:
            estoque = uow.estoque.get_all()
        return [nivel(item, atual) for item, atual in estoque.items()]

    def reabastecer(self, item: ItemEstoque, quantidade: int) -> NivelReservatorio:
        """RN09 numa transação: só em MANUTENCAO e até a capacidade, sem reposição parcial."""
        with self._uow_factory() as uow:
            maquina = atualizar_preparo(uow, self._clock.now())
            nova = reabastecer(maquina, item, uow.estoque.get_all()[item], quantidade)
            uow.estoque.set(item, nova)
        return nivel(item, nova)
