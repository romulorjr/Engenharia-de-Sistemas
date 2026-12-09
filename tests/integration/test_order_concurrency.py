"""RN02, RN03, ADR 0002 (#36): dois pedidos simultâneos, conexões independentes.

Cada thread tem a sua unidade de trabalho (sessão e conexão próprias) sobre o mesmo
arquivo SQLite; ``threading.Barrier`` solta as duas juntas. Nenhum ``sleep``.
"""

import threading
from dataclasses import replace

import pytest

from maquina_cafe.domain.errors import DomainError, MaquinaOcupadaError
from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.domain.stock import CAPACIDADES, ItemEstoque
from maquina_cafe.persistence.runtime import Database
from maquina_cafe.services.orders import PedidoService

REPETICOES = 20


def disputar(servico: PedidoService, produto_id: int) -> list[object]:
    """Dois ``criar`` ao mesmo tempo; devolve o resultado (pedido ou exceção) de cada um."""
    barrier = threading.Barrier(2)
    resultados: list[object] = []

    def pedir() -> None:
        barrier.wait()
        try:
            resultados.append(servico.criar(produto_id, 0))
        except DomainError as erro:
            resultados.append(erro)

    threads = [threading.Thread(target=pedir) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return resultados


@pytest.mark.parametrize("credito", [2000, 400], ids=["credito-para-dois", "credito-para-um"])
def test_order_atomicity_and_concurrency(tmp_path, clock, credito):
    """20 vezes: exatamente um aceito, o outro MAQUINA_OCUPADA; débito e pedido uma única vez."""
    for rodada in range(REPETICOES):
        banco = Database(f"sqlite:///{tmp_path / f'rodada-{rodada}.db'}")
        banco.initialize()
        try:
            with banco.unit_of_work() as uow:
                uow.maquina.save(replace(uow.maquina.get(), credito_centavos=credito))
            resultados = disputar(PedidoService(banco.unit_of_work, clock), produto_id=1)
            aceitos = [r for r in resultados if not isinstance(r, DomainError)]
            recusados = [r for r in resultados if isinstance(r, DomainError)]
            assert len(aceitos) == 1, resultados
            assert [type(r) for r in recusados] == [MaquinaOcupadaError]
            with banco.unit_of_work() as uow:
                maquina = uow.maquina.get()
                estoque = uow.estoque.get_all()
                assert (maquina.estado, maquina.credito_centavos) == (
                    EstadoMaquina.PREPARANDO,
                    credito - 400,
                )
                assert CAPACIDADES[ItemEstoque.COPOS] - estoque[ItemEstoque.COPOS] == 1
                assert CAPACIDADES[ItemEstoque.AGUA] - estoque[ItemEstoque.AGUA] == 40
                assert uow.pedidos.get(1) is not None
                assert uow.pedidos.get(2) is None
        finally:
            banco.dispose()
