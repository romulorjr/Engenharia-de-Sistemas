"""RN07, RN08, D-4f (#15): limpeza obrigatória e POST /operador/limpeza via HTTP."""

from dataclasses import replace

import pytest

LIMPEZA = "/operador/limpeza"
MANUTENCAO = "/operador/manutencao"


def gravar(uow_factory, **campos) -> None:
    with uow_factory() as uow:
        uow.maquina.save(replace(uow.maquina.get(), **campos))


def concluir_um_preparo(client, clock, em_preparo, contador_antes, uow_factory) -> None:
    gravar(uow_factory, preparos_desde_limpeza=contador_antes)
    em_preparo(credito_restante=500)
    clock.advance(5)


def test_cleaning_cycle(client, clock, auth_headers, uow_factory, em_preparo):
    """30ª conclusão → AGUARDANDO_LIMPEZA; pedidos e crédito 503; troco 200; ciclo de limpeza."""
    concluir_um_preparo(client, clock, em_preparo, 29, uow_factory)
    assert client.get("/status").json() == {"estado": "AGUARDANDO_LIMPEZA", "credito": 5.0}
    pedido = client.post("/pedidos", json={"produtoId": 1, "acucar": 0})
    credito = client.post("/credito", json={"valor": 1.00})
    for resposta in (pedido, credito):
        assert (resposta.status_code, resposta.json()["erro"]) == (503, "LIMPEZA_PENDENTE")
    assert client.post("/troco").json() == {"valorDevolvido": 5.0, "credito": 0.0}

    assert client.post(MANUTENCAO, json={"acao": "ENTRAR"}, headers=auth_headers).status_code == 200
    limpeza = client.post(LIMPEZA, headers=auth_headers)
    assert (limpeza.status_code, limpeza.content) == (
        200,
        b'{"estado":"MANUTENCAO","preparosDesdeLimpeza":0}',
    )
    sair = client.post(MANUTENCAO, json={"acao": "SAIR"}, headers=auth_headers)
    assert sair.json() == {"estado": "PRONTA"}
    gravar(uow_factory, credito_centavos=400)
    assert client.post("/pedidos", json={"produtoId": 1, "acucar": 0}).status_code == 201


def test_29th_completion_returns_to_pronta(client, clock, uow_factory, em_preparo):
    concluir_um_preparo(client, clock, em_preparo, 28, uow_factory)
    assert client.get("/status").json()["estado"] == "PRONTA"
    with uow_factory() as uow:
        assert uow.maquina.get().preparos_desde_limpeza == 29


def test_exit_without_cleaning_keeps_pending(client, clock, auth_headers, uow_factory, em_preparo):
    """RN08: sair da manutenção sem limpar volta a AGUARDANDO_LIMPEZA."""
    concluir_um_preparo(client, clock, em_preparo, 29, uow_factory)
    client.post(MANUTENCAO, json={"acao": "ENTRAR"}, headers=auth_headers)
    sair = client.post(MANUTENCAO, json={"acao": "SAIR"}, headers=auth_headers)
    assert sair.json() == {"estado": "AGUARDANDO_LIMPEZA"}


@pytest.mark.parametrize("com_token", [False, True])
def test_cleaning_errors(client, auth_headers, uow_factory, com_token):
    """Sem token: 401. Em PRONTA: 409 ESTADO_INVALIDO. Contador inalterado nos dois."""
    gravar(uow_factory, preparos_desde_limpeza=12)
    resposta = client.post(LIMPEZA, headers=auth_headers if com_token else {})
    esperado = (409, "ESTADO_INVALIDO") if com_token else (401, "NAO_AUTORIZADO")
    assert (resposta.status_code, resposta.json()["erro"]) == esperado
    with uow_factory() as uow:
        assert uow.maquina.get().preparos_desde_limpeza == 12


def test_openapi_documents_cleaning(client):
    operacao = client.get("/openapi.json").json()["paths"][LIMPEZA]["post"]
    assert {"200", "401", "409"} <= set(operacao["responses"])
    assert operacao["security"] == [{"HTTPBearer": []}]
