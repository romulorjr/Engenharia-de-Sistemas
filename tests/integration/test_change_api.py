"""RN06 (#8): POST /troco devolve todo o crédito, em qualquer estado, uma única vez."""

import threading
from dataclasses import replace

import pytest

from maquina_cafe.domain.machine import EstadoMaquina
from maquina_cafe.services.credit import CreditoService


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def test_change_returns_all_credit_and_zeroes_it(client, uow_factory):
    """Exemplo 7 do PDF: crédito 3,50 → devolve 3,50 e o crédito fica 0,00."""
    gravar(uow_factory, credito_centavos=350)
    resposta = client.post("/troco")
    assert resposta.status_code == 200
    assert resposta.content == b'{"valorDevolvido":3.50,"credito":0.00}'
    assert client.get("/status").json()["credito"] == 0


def test_change_with_zero_credit(client):
    assert client.post("/troco").content == b'{"valorDevolvido":0.00,"credito":0.00}'


@pytest.mark.parametrize(
    "estado",
    [EstadoMaquina.PREPARANDO, EstadoMaquina.MANUTENCAO, EstadoMaquina.AGUARDANDO_LIMPEZA],
)
def test_change_all_states(client, uow_factory, em_preparo, estado):
    if estado is EstadoMaquina.PREPARANDO:
        em_preparo(credito_restante=500)
    else:
        gravar(uow_factory, estado=estado, credito_centavos=500)
    assert client.post("/troco").json() == {"valorDevolvido": 5.0, "credito": 0.0}
    with uow_factory() as uow:
        assert uow.maquina.get().estado is estado


def test_change_concurrent_requests_return_credit_once(client, uow_factory, clock):
    """Duas solicitações simultâneas, 10 vezes: a soma devolvida é sempre o saldo anterior."""
    servico = CreditoService(uow_factory, clock)

    def pedir(barrier: threading.Barrier, devolvidos: list[int]) -> None:
        barrier.wait()
        devolvidos.append(servico.devolver_troco().valor_devolvido_centavos)

    for _ in range(10):
        gravar(uow_factory, credito_centavos=2000)
        barrier = threading.Barrier(2)
        devolvidos: list[int] = []
        threads = [threading.Thread(target=pedir, args=(barrier, devolvidos)) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert sorted(devolvidos) == [0, 2000]


def test_openapi_documents_change(client):
    operacao = client.get("/openapi.json").json()["paths"]["/troco"]["post"]
    esquema = operacao["responses"]["200"]["content"]["application/json"]["schema"]
    assert esquema["$ref"].endswith("/TrocoResponse")
