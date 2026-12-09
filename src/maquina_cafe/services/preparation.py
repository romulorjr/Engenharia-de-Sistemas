"""Atualizar o preparo antes de decidir (ADR 0003 item 5, RN04; contratos C-07 e C-13).

Todo serviço que lê ou muda estado, crédito ou pedidos chama
``atualizar_preparo(uow, clock.now())`` primeiro, na mesma unidade de trabalho, e
usa a ``Maquina`` devolvida. Sem timer: o preparo vencido é concluído na próxima
operação (sugestão do PDF em RN04).
"""

from dataclasses import replace
from datetime import datetime

from maquina_cafe.domain.machine import EstadoMaquina, Maquina
from maquina_cafe.domain.state import estado_apos_conclusao
from maquina_cafe.services.unit_of_work import UnitOfWork


def atualizar_preparo(uow: UnitOfWork, agora: datetime) -> Maquina:
    """Conclui o pedido em preparo se ``agora >= previsao_termino``. Idempotente.

    Grava pedido, contador e estado na unidade de trabalho recebida (o commit é de quem
    a abriu). Fora de PREPARANDO, devolve a máquina sem gravar nada.
    """
    maquina = uow.maquina.get()
    if maquina.estado is not EstadoMaquina.PREPARANDO:
        return maquina
    pedido = uow.pedidos.get_em_preparo()
    if pedido is None:
        raise RuntimeError("Máquina PREPARANDO sem pedido EM_PREPARO.")
    if agora < pedido.previsao_termino:
        return maquina
    uow.pedidos.save(pedido.concluir())
    contada = replace(maquina, preparos_desde_limpeza=maquina.preparos_desde_limpeza + 1)
    concluida = replace(contada, estado=estado_apos_conclusao(contada))
    uow.maquina.save(concluida)
    return concluida
