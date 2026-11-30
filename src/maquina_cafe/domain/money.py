"""Formatação de valores em centavos para mensagens ao usuário.

Dinheiro é sempre um inteiro em centavos no domínio (ADR 0005). Este módulo só
transforma centavos em texto no formato brasileiro, como nos exemplos do PDF
("Crédito de R$ 3,50 não cobre o preço de R$ 7,00.").
"""


def format_brl(centavos: int) -> str:
    """Formata ``centavos`` como ``R$ 1.234,56``."""
    sinal = "-" if centavos < 0 else ""
    reais, resto = divmod(abs(centavos), 100)
    inteiro = f"{reais:,}".replace(",", ".")
    return f"{sinal}R$ {inteiro},{resto:02d}"
