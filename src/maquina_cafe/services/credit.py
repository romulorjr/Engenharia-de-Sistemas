"""Crédito, troco e status da máquina (RN01, RN06, D-4a, D-4b; contrato C-15)."""

from dataclasses import dataclass

from maquina_cafe.domain.credit import devolver_troco, inserir_credito
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.services.clock import Clock
from maquina_cafe.services.preparation import atualizar_preparo
from maquina_cafe.services.unit_of_work import UnitOfWorkFactory


@dataclass(frozen=True)
class StatusMaquina:
    estado: EstadoMaquina
    credito_centavos: int


@dataclass(frozen=True)
class Troco:
    valor_devolvido_centavos: int
    credito_centavos: int


class CreditoService:
    def __init__(self, uow_factory: UnitOfWorkFactory, clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def inserir(self, valor_centavos: int) -> int:
        """Soma o valor ao crédito numa transação; devolve o saldo novo em centavos."""
        with self._uow_factory() as uow:
            maquina = atualizar_preparo(uow, self._clock.now())
            nova = inserir_credito(maquina, valor_centavos)
            uow.maquina.save(nova)
        return nova.credito_centavos

    def status(self) -> StatusMaquina:
        """Estado (já com o preparo vencido concluído) e crédito atual."""
        with self._uow_factory() as uow:
            maquina = atualizar_preparo(uow, self._clock.now())
        return StatusMaquina(maquina.estado, maquina.credito_centavos)

    def devolver_troco(self) -> Troco:
        """RN06: devolve todo o crédito e o zera, numa transação, em qualquer estado."""
        with self._uow_factory() as uow:
            maquina = atualizar_preparo(uow, self._clock.now())
            valor, nova = devolver_troco(maquina)
            uow.maquina.save(nova)
        return Troco(valor, nova.credito_centavos)
