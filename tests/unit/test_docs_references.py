"""ENG-QUAL (#20): os testes citados no documento de caixa-preta existem."""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def test_black_box_document_cites_existing_tests():
    citados = set(
        re.findall(r"`(test_\w+)`", (RAIZ / "docs/testes/caixa-preta.md").read_text("utf-8"))
    )
    codigo = "\n".join(p.read_text("utf-8") for p in (RAIZ / "tests").rglob("*.py"))
    definidos = set(re.findall(r"^def (test_\w+)", codigo, flags=re.MULTILINE))
    assert citados
    assert sorted(citados - definidos) == []
