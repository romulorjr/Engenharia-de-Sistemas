"""Entrar e sair da manutenção e registrar a limpeza (RN07, RN08; contrato C-14)."""

from enum import StrEnum

from maquina_cafe.domain.machine import EstadoMaquina, Maquina
from maquina_cafe.domain.maintenance import entrar_manutencao, registrar_limpeza, sair_manutencao
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.preparation import atualizar_preparo
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


class AcaoManutencao(StrEnum):
    ENTRAR = "ENTRAR"
    SAIR = "SAIR"


_TRANSICAO = {AcaoManutencao.ENTRAR: entrar_manutencao, AcaoManutencao.SAIR: sair_manutencao}


class ManutencaoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def executar(self, acao: AcaoManutencao) -> EstadoMaquina:
        """Preparo vencido conclui antes; crédito, estoque e contador não mudam."""
        with self._uow_factory() as uow:
            maquina = atualizar_preparo(uow, self._clock.now())
            nova = _TRANSICAO[acao](maquina)
            uow.maquina.save(nova)
        return nova.estado

    def registrar_limpeza(self) -> Maquina:
        """RN07: só em MANUTENCAO; zera o contador numa transação."""
        with self._uow_factory() as uow:
            nova = registrar_limpeza(atualizar_preparo(uow, self._clock.now()))
            uow.maquina.save(nova)
        return nova
