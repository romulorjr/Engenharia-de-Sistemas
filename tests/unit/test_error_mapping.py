"""ENG-API (#18), ADR 0003: mapeamento de exceções e tradução da validação."""

import pytest

from maquina_cafe.api.errors import (
    ERROR_CATALOG,
    ERROR_MAP,
    DetalheErro,
    Erro,
    Motivo,
    error_body,
    error_responses,
    field_name,
    lookup_domain_error,
    reason_for,
    validation_details,
    validation_message,
)
from maquina_cafe.domain import errors as domain

ADR_0003 = {
    "DADOS_INVALIDOS": 400,
    "LIMITE_CREDITO_EXCEDIDO": 400,
    "CREDITO_INSUFICIENTE": 402,
    "PRODUTO_NAO_ENCONTRADO": 404,
    "PEDIDO_NAO_ENCONTRADO": 404,
    "ESTOQUE_INSUFICIENTE": 409,
    "MAQUINA_OCUPADA": 409,
    "ESTADO_INVALIDO": 409,
    "PEDIDO_NAO_CANCELAVEL": 409,
    "CAPACIDADE_EXCEDIDA": 422,
    "MAQUINA_EM_MANUTENCAO": 503,
    "LIMPEZA_PENDENTE": 503,
}


def concrete_subclasses(cls: type) -> set[type]:
    """Subclasses definidas em ``maquina_cafe.domain.errors`` (ignora classes de teste)."""
    found = set()
    for sub in cls.__subclasses__():
        if sub.__module__ == domain.__name__:
            found.add(sub)
        found |= concrete_subclasses(sub)
    return found


def test_every_domain_error_is_mapped():
    """Toda subclasse de DomainError tem status e código (ADR 0003)."""
    assert set(ERROR_MAP) == concrete_subclasses(domain.DomainError)


def test_error_map_matches_adr_0003():
    assert {codigo: status for status, codigo in ERROR_MAP.values()} == ADR_0003


def test_lookup_uses_base_classes_and_ignores_unmapped_base():
    class Especifico(domain.MaquinaOcupadaError):
        pass

    assert lookup_domain_error(Especifico()) == (409, "MAQUINA_OCUPADA")
    assert lookup_domain_error(domain.DomainError()) is None


@pytest.mark.parametrize(
    ("loc", "tipo", "campo"),
    [
        (("body", "valor"), "missing", "valor"),
        (("query", "from"), "missing", "from"),
        (("path", "item_id"), "int_parsing", "item_id"),
        (("body", "itens", 0, "qtd"), "int_parsing", "itens.0.qtd"),
        (("body",), "missing", "corpo"),
        ((), "missing", "corpo"),
        (("body", 12), "json_invalid", "corpo"),
        (("valor",), "missing", "valor"),
    ],
)
def test_field_name(loc, tipo, campo):
    assert field_name(loc, tipo) == campo


@pytest.mark.parametrize(
    ("tipo", "motivo"),
    [
        ("missing", Motivo.CAMPO_OBRIGATORIO),
        ("json_invalid", Motivo.JSON_INVALIDO),
        ("int_parsing", Motivo.TIPO_INVALIDO),
        ("int_type", Motivo.TIPO_INVALIDO),
        ("int_from_float", Motivo.TIPO_INVALIDO),
        ("model_attributes_type", Motivo.TIPO_INVALIDO),
        ("greater_than_equal", Motivo.ABAIXO_DO_MINIMO),
        ("greater_than", Motivo.ABAIXO_DO_MINIMO),
        ("less_than_equal", Motivo.ACIMA_DO_MAXIMO),
        ("less_than", Motivo.ACIMA_DO_MAXIMO),
        ("CASAS_DECIMAIS", Motivo.CASAS_DECIMAIS),
        ("FORMATO_INVALIDO", Motivo.FORMATO_INVALIDO),
        ("literal_error", Motivo.VALOR_INVALIDO),
        ("tipo_que_nao_existe", Motivo.VALOR_INVALIDO),
    ],
)
def test_reason_for(tipo, motivo):
    assert reason_for(tipo) == motivo


def test_validation_details_and_message_for_one_problem():
    detalhes = validation_details([{"type": "less_than_equal", "loc": ("body", "acucar")}])
    assert detalhes == [DetalheErro(campo="acucar", motivo=Motivo.ACIMA_DO_MAXIMO)]
    assert validation_message(detalhes) == (
        "Dados inválidos: 'acucar' está acima do máximo permitido."
    )


def test_validation_message_counts_problems():
    detalhes = validation_details(
        [{"type": "missing", "loc": ("body", "a")}, {"type": "missing", "loc": ("body", "b")}]
    )
    assert validation_message(detalhes) == "Dados inválidos: 2 problemas encontrados."


@pytest.mark.parametrize("motivo", list(Motivo))
def test_every_reason_has_a_message(motivo):
    detalhe = DetalheErro(campo="x", motivo=motivo)
    assert validation_message([detalhe]).startswith("Dados inválidos: 'x' ")


def test_detalhe_has_only_campo_and_motivo():
    with pytest.raises(ValueError, match="extra"):
        DetalheErro(campo="x", motivo=Motivo.VALOR_INVALIDO, texto="livre")  # type: ignore[call-arg]


def test_error_body_omits_empty_details():
    assert error_body("MAQUINA_OCUPADA", "Ocupada.") == {
        "erro": "MAQUINA_OCUPADA",
        "mensagem": "Ocupada.",
    }
    detalhe = DetalheErro(campo="valor", motivo=Motivo.CASAS_DECIMAIS)
    assert error_body("DADOS_INVALIDOS", "x", [detalhe])["detalhes"] == [
        {"campo": "valor", "motivo": "CASAS_DECIMAIS"}
    ]


def test_error_catalog_has_every_code_and_the_pdf_example():
    esperado = {
        **ADR_0003,
        "NAO_ENCONTRADO": 404,
        "METODO_NAO_PERMITIDO": 405,
        "NAO_AUTORIZADO": 401,
        "CREDENCIAIS_INVALIDAS": 401,
        "ERRO_INTERNO": 500,
    }
    assert {codigo: status for codigo, (status, _) in ERROR_CATALOG.items()} == esperado
    assert ERROR_CATALOG["CREDITO_INSUFICIENTE"][1] == (
        "Crédito de R$ 3,50 não cobre o preço de R$ 7,00."
    )


def test_error_responses_groups_codes_by_status():
    respostas = error_responses("ESTOQUE_INSUFICIENTE", "MAQUINA_OCUPADA", "CREDITO_INSUFICIENTE")
    assert set(respostas) == {402, 409}
    conflito = respostas[409]
    assert conflito["model"] is Erro
    assert conflito["description"] == "Erros: ESTOQUE_INSUFICIENTE, MAQUINA_OCUPADA"
    exemplos = conflito["content"]["application/json"]["examples"]
    assert exemplos["MAQUINA_OCUPADA"]["value"] == {
        "erro": "MAQUINA_OCUPADA",
        "mensagem": "A máquina está preparando outra bebida.",
    }


def test_error_responses_rejects_unknown_codes():
    with pytest.raises(ValueError, match="NAO_EXISTE"):
        error_responses("MAQUINA_OCUPADA", "NAO_EXISTE")
