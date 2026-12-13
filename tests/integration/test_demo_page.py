"""Página de demonstração (#33): servida pela API e sem regra de negócio no cliente.

Testes estruturais: leem os arquivos servidos em ``/demo/`` como texto. O
comportamento no navegador fica no roteiro manual do PR (design da #33).
"""

import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from maquina_cafe.api import app as app_module
from maquina_cafe.config import Settings

ROUTE = re.compile(r'\[\s*"(GET|POST|PUT|PATCH|DELETE)"\s*,\s*"(/[^"]*)"\s*\]')
COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.DOTALL)
NUMBER = re.compile(r"(?<![\w$.])\d+(?:\.\d+)?(?![\w.])")
# Únicos números aceitos em app.js. Qualquer outro pode ser regra copiada do PDF
# (preço, capacidade, limiar, moeda, limite de crédito, faixa de açúcar).
ALLOWED_NUMBERS = {
    "0": "falha de rede (status 0), lista vazia e contador de açúcar que não fica negativo",
    "2000": "intervalo de consulta do pedido em ms (Requisito 2.5)",
    "401": "resposta que descarta o token do operador (Requisito 3.3)",
}
# Único caminho fora de ROUTES: o prefixo que decide se a chamada leva o token.
ALLOWED_PATHS = {"/operador/": "rotas que recebem o cabeçalho Authorization (Requisito 3.1)"}
FORBIDDEN_APIS = (
    "innerHTML",
    "outerHTML",
    "insertAdjacentHTML",
    "localStorage",
    "sessionStorage",
    "document.cookie",
)


@pytest.fixture
def script(client: TestClient) -> str:
    resposta = client.get("/demo/app.js")
    assert resposta.status_code == 200
    return resposta.text


def routes_block(script: str) -> str:
    match = re.search(r"const ROUTES = Object\.freeze\(\{(.*?)\}\);", script, re.DOTALL)
    assert match, "app.js deve declarar as rotas em const ROUTES = Object.freeze({...});"
    return match.group(1)


def test_demo_page_is_served(client: TestClient) -> None:
    pagina = client.get("/demo/")
    assert pagina.status_code == 200
    assert pagina.headers["content-type"].startswith("text/html")
    assert '<script type="module" src="app.js">' in pagina.text
    assert "Café" in pagina.text
    for elemento in ('id="display"', 'id="cardapio"', 'id="troco-cancelar"', 'id="copo"'):
        assert elemento in pagina.text, f"painel sem {elemento}"
    sem_barra = client.get("/demo", follow_redirects=False)
    assert sem_barra.status_code == 307
    assert sem_barra.headers["location"].endswith("/demo/")
    script = client.get("/demo/app.js")
    assert script.status_code == 200
    assert "javascript" in script.headers["content-type"]
    estilo = client.get("/demo/style.css")
    assert estilo.status_code == 200
    assert estilo.headers["content-type"].startswith("text/css")


def test_demo_missing_file_uses_error_envelope(client: TestClient) -> None:
    resposta = client.get("/demo/nao-existe.js")
    assert resposta.status_code == 404
    assert resposta.json()["erro"] == "NAO_ENCONTRADO"


def test_app_starts_without_demo_folder(
    settings: Settings, clock, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(app_module, "DEMO_DIR", tmp_path / "sem-demo")
    with TestClient(app_module.create_app(settings, clock=clock)) as cliente:
        assert cliente.get("/status").status_code == 200
        assert cliente.get("/demo/").status_code == 404


def test_demo_routes_exist_in_openapi(client: TestClient, script: str) -> None:
    rotas = ROUTE.findall(routes_block(script))
    assert rotas, "ROUTES está vazio"
    paths = client.get("/openapi.json").json()["paths"]
    for method, path in rotas:
        assert method.lower() in paths.get(path, {}), f"{method} {path} não está no OpenAPI"
    # Uma única chamada de rede; caminhos só em ROUTES e relativos (mesma origem).
    codigo = COMMENT.sub("", script)
    assert codigo.count("fetch(") == 1
    fora_de_routes = codigo.replace(routes_block(script), "")
    caminhos = set(re.findall(r"[\"'`](/[^\"'`]*)[\"'`]", fora_de_routes))
    assert caminhos <= ALLOWED_PATHS.keys(), f"caminhos fora de ROUTES: {sorted(caminhos)}"
    assert "://" not in codigo
    # Toda referência ROUTES.x existe, e toda rota declarada é usada.
    chaves = set(re.findall(r"^\s*(\w+):\s*\[", routes_block(script), re.MULTILINE))
    usadas = set(re.findall(r"\bROUTES\.(\w+)", fora_de_routes))
    assert usadas == chaves, f"sem uso: {chaves - usadas}; inexistentes: {usadas - chaves}"


def test_demo_script_has_no_business_constants(client: TestClient, script: str) -> None:
    codigo = COMMENT.sub("", script)
    extras = set(NUMBER.findall(codigo)) - ALLOWED_NUMBERS.keys()
    assert not extras, f"números não permitidos em app.js: {sorted(extras)}"
    assert not re.search(r"R\$\s*\d", codigo)
    # Exceção de 10/12: moedas e cédulas são atalhos de valor no HTML; quem aceita é o servidor.
    pagina = client.get("/demo/").text
    assert re.findall(r'data-valor="[^"]+"', pagina), "a página deve ter moedas e cédulas"
    assert 'id="valor-credito"' in pagina, "campo de valor livre, para mostrar a recusa (RN01)"
    assert "Number(botao.dataset.valor)" in codigo
    assert "api(ROUTES.credito, { body: { valor } })" in codigo


@pytest.mark.parametrize("proibido", FORBIDDEN_APIS)
def test_demo_script_never_uses_inner_html(script: str, proibido: str) -> None:
    assert proibido not in script
