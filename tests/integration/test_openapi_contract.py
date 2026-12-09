"""E02, ENG-DOC (#21): o contrato escrito à mão confere com o OpenAPI gerado pela aplicação.

``docs/api/openapi.yaml`` é lido linha a linha (sem dependência nova de YAML): caminhos com
dois espaços, métodos com quatro, ``x-status`` e códigos de resposta mais adentro.
"""

import re
from pathlib import Path

CONTRATO = Path(__file__).resolve().parents[2] / "docs/api/openapi.yaml"
METODOS = ("get", "post", "put", "delete", "patch")


def operacoes_documentadas() -> dict[tuple[str, str], dict]:
    operacoes: dict[tuple[str, str], dict] = {}
    caminho = atual = None
    em_respostas = False
    for linha in CONTRATO.read_text(encoding="utf-8").splitlines():
        if linha.startswith("components:"):
            break
        if m := re.match(r"^  (/\S*):$", linha):
            caminho = m.group(1)
        elif (m := re.match(r"^    (\w+):$", linha)) and m.group(1) in METODOS:
            atual = operacoes.setdefault(
                (m.group(1), caminho), {"status": None, "respostas": set()}
            )
            em_respostas = False
        elif atual is not None and (m := re.match(r"^      x-status: (\w+)$", linha)):
            atual["status"] = m.group(1)
        elif atual is not None and linha == "      responses:":
            em_respostas = True
        elif atual is not None and em_respostas and (m := re.match(r'^        "(\d{3})":$', linha)):
            atual["respostas"].add(m.group(1))
        elif re.match(r"^      \S", linha):
            em_respostas = False
    return operacoes


def test_openapi_contract(client):
    """As 14 rotas do PDF existem no OpenAPI gerado, implementadas, com os códigos documentados."""
    gerado = client.get("/openapi.json").json()
    documentadas = operacoes_documentadas()
    assert len(documentadas) == 14
    for (metodo, caminho), info in documentadas.items():
        assert info["status"] == "implemented", (metodo, caminho)
        operacao = gerado["paths"][caminho][metodo]
        faltando = info["respostas"] - set(operacao["responses"])
        assert not faltando, (metodo, caminho, faltando)
    assert "bearerAuth" in gerado["components"]["securitySchemes"]


def test_generated_openapi_has_no_undocumented_route(client):
    """Toda rota da aplicação (fora as de documentação) está no contrato escrito à mão."""
    gerado = client.get("/openapi.json").json()["paths"]
    rotas = {(m, c) for c, ops in gerado.items() for m in ops if m in METODOS}
    assert rotas == set(operacoes_documentadas())
