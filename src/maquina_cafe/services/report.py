"""Relatório de vendas por período (RN12; #17)."""

from datetime import datetime

from maquina_cafe.domain.report import Relatorio, gerar_relatorio, validar_periodo
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.preparation import atualizar_preparo
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


class RelatorioService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def gerar(self, inicio: datetime, fim: datetime) -> Relatorio:
        """Preparo vencido conclui antes (C-07), para entrar no relatório."""
        validar_periodo(inicio, fim)
        with self._uow_factory() as uow:
            atualizar_preparo(uow, self._clock.now())
            pedidos = uow.pedidos.list_concluidos(inicio, fim)
        return gerar_relatorio(inicio, fim, pedidos)
