"""E02 (#21): a coleção Postman roda do começo ao fim contra a API.

Executa cada requisição da coleção na ordem, com o ``TestClient`` e o relógio falso no
lugar da espera real, e confere as asserções escritas nos scripts de teste da coleção
(``to.have.status`` e ``to.eql``). Se uma rota ou um corpo mudar, este teste falha.
"""

import json
import re
from pathlib import Path
from typing import Any

COLECAO = (
    Path(__file__).resolve().parents[2] / "docs/api/postman/maquina-cafe.postman_collection.json"
)
STATUS = re.compile(r"to\.have\.status\((\d+)\)")
IGUAL = re.compile(r"pm\.expect\(pm\.response\.json\(\)(.*?)\)\.to\.eql\((.*)\)\);$")
GUARDAR = re.compile(r'pm\.collectionVariables\.set\("(\w+)", pm\.response\.json\(\)(.*?)\);$')
ESPERA = re.compile(r"setTimeout\(\(\) => \{\}, (\d+)\)")
TOKEN = re.compile(r"\.(\w+)|\[(\d+)\]")


def ler(valor: Any, caminho: str) -> Any:
    """Segue um caminho JavaScript simples (``.a``, ``[0]``, ``.length``) num JSON."""
    for nome, indice in TOKEN.findall(caminho):
        if nome == "length":
            valor = len(valor)
        elif nome:
            valor = valor[nome]
        else:
            valor = valor[int(indice)]
    return valor


def requisicoes(colecao: dict) -> list[dict]:
    return [item for pasta in colecao["item"] for item in pasta["item"]]


def script(item: dict, evento: str) -> list[str]:
    return next((e["script"]["exec"] for e in item["event"] if e["listen"] == evento), [])


def test_postman_collection_runs_end_to_end(client, clock, settings):
    colecao = json.loads(COLECAO.read_text(encoding="utf-8"))
    variaveis = {v["key"]: v["value"] for v in colecao["variable"]}
    variaveis |= {
        "baseUrl": "",
        "usuario": settings.operador_usuario,
        "senha": settings.operador_senha,
    }

    def trocar(texto: str) -> str:
        return re.sub(r"\{\{(\w+)\}\}", lambda m: str(variaveis[m.group(1)]), texto)

    itens = requisicoes(colecao)
    assert len(itens) == 23
    for item in itens:
        for linha in script(item, "prerequest"):
            if espera := ESPERA.search(linha):
                clock.advance(int(espera.group(1)) / 1000)
        pedido = item["request"]
        cabecalhos = {h["key"]: trocar(h["value"]) for h in pedido["header"]}
        corpo = trocar(pedido["body"]["raw"]).encode() if "body" in pedido else None
        resposta = client.request(
            pedido["method"], trocar(pedido["url"]["raw"]), content=corpo, headers=cabecalhos
        )
        testes = script(item, "test")
        esperado = int(STATUS.search(testes[0]).group(1))
        assert resposta.status_code == esperado, (item["name"], resposta.text)
        for linha in testes[1:]:
            if igual := IGUAL.search(linha):
                obtido = ler(resposta.json(), igual.group(1))
                assert obtido == json.loads(igual.group(2)), (item["name"], igual.group(1))
            elif guardar := GUARDAR.search(linha):
                variaveis[guardar.group(1)] = ler(resposta.json(), guardar.group(2))
            else:
                raise AssertionError(f"Linha de teste não reconhecida em {item['name']}: {linha}")
