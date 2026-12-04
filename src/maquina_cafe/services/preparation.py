"""Atualizar o preparo antes de decidir (ADR 0003 item 5, RN04; contrato C-07).

Todo serviço que lê ou muda estado, crédito ou pedidos chama
``atualizar_preparo(uow, clock.now())`` primeiro, na mesma unidade de trabalho, e
usa a ``Maquina`` devolvida.

Esboço da #7: só lê a máquina. A #10 troca o corpo para concluir o preparo vencido;
a assinatura não muda.
"""

from datetime import datetime

from maquina_cafe.domain.machine import Maquina
from maquina_cafe.services.unit_of_work import UnitOfWork


def atualizar_preparo(uow: UnitOfWork, agora: datetime) -> Maquina:
    return uow.maquina.get()
