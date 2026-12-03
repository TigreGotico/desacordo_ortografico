"""AO1990 Base XIX 1º: "A letra minúscula inicial é usada: ... b) Nos nomes dos dias,
meses, estações do ano: segunda-feira; outubro; primavera."

So a conversion toward AO1990 lowers a month or season name mid-sentence and never
raises a lowercase one. A capital that opens a sentence stays.

The clause sets the initial letter only. A name written in capitals throughout, as in a
heading or a sign, keeps its capitals in every direction.
"""
import pytest

from desacordo_ortografico import convert

PATHS = [("pre-ao1990-br", "ao1990-br"), ("pre-ao1990-pt", "ao1990-pt")]


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("word", ["janeiro", "outubro", "primavera"])
def test_lowercase_name_stays_lowercase(src, dst, word):
    assert convert(word, src, dst) == word


@pytest.mark.parametrize("src, dst", PATHS)
def test_capital_mid_sentence_is_lowered(src, dst):
    assert convert("Chegou em Outubro.", src, dst) == "Chegou em outubro."


@pytest.mark.parametrize("src, dst", PATHS)
def test_capital_opening_a_sentence_stays(src, dst):
    assert convert("Outubro chegou.", src, dst) == "Outubro chegou."


@pytest.mark.parametrize("src, dst", PATHS + [(dst, src) for src, dst in PATHS])
@pytest.mark.parametrize("text", ["ABRE EM JANEIRO", "CHEGOU NA PRIMAVERA.", "JANEIRO CHEGOU.",
                                  "Chegou em OUTUBRO."])
def test_name_in_capitals_keeps_them(src, dst, text):
    assert convert(text, src, dst) == text


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("text", ["Leio O Primeiro de Janeiro.", "Vive no Rio de Janeiro.",
                                  "O Primeiro de Janeiro abriu em março."])
def test_month_inside_a_name_keeps_its_capital(src, dst, text):
    """Base XIX 2.º f: "Nos títulos de periódicos, que retêm o itálico: O Primeiro de
    Janeiro, O Estado de São Paulo". 2.º b gives toponyms a capital: "Rio de Janeiro"."""
    assert convert(text, src, dst) == text


@pytest.mark.parametrize("src, dst", PATHS)
def test_month_after_a_lowercase_or_numeral_is_lowered(src, dst):
    assert convert("Chegou a 5 de Outubro.", src, dst) == "Chegou a 5 de outubro."


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("text, expected", [
    ("Início de Março foi frio.", "Início de março foi frio."),
    ("Meados de Maio chegou.", "Meados de maio chegou."),
    ("Fim de Janeiro", "Fim de janeiro"),
    ("Final de Abril chegou.", "Final de abril chegou."),
    ("Princípio de Outubro foi frio.", "Princípio de outubro foi frio."),
])
def test_month_after_a_period_noun_is_lowered(src, dst, text, expected):
    """Base XIX 1.º b: "Nos nomes dos dias, meses, estações do ano: segunda-feira;
    outubro; primavera". A period noun is a common noun, not part of a name."""
    assert convert(text, src, dst) == expected
