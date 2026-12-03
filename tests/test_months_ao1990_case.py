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


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("text, expected", [
    ("Começo de Março foi frio.", "Começo de março foi frio."),
    ("Fins de Maio chegou.", "Fins de maio chegou."),
    ("Metade de Agosto passou.", "Metade de agosto passou."),
    ("Foi frio. Começo de Março chegou.", "Foi frio. Começo de março chegou."),
    ("Foi frio.\nMetade de Agosto passou.", "Foi frio.\nMetade de agosto passou."),
    ("Chegou em fins de Maio.", "Chegou em fins de maio."),
    ("Ficou com metade de Agosto.", "Ficou com metade de agosto."),
])
def test_period_noun_opening_a_phrase_or_after_lowercase_lowers_the_month(src, dst, text, expected):
    """Base XIX 1.º b."""
    assert convert(text, src, dst) == expected


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("text", ["Praça Final de Maio", "A Rua Fim de Janeiro",
                                  "Vive na Avenida Fins de Maio.", "Rua Começo de Março"])
def test_period_noun_after_a_capitalised_word_is_a_name(src, dst, text):
    """Base XIX 2.º b, 2.º f: a street name keeps the capital of the month."""
    assert convert(text, src, dst) == text


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("text, expected", [
    ("No Início de Março partimos.", "No Início de março partimos."),
    ("Desde o Fim de Maio", "Desde o Fim de maio"),
    ("Em Meados de Abril", "Em Meados de abril"),
    ("Foi frio. No Início de Março partimos.", "Foi frio. No Início de março partimos."),
])
def test_article_or_preposition_opening_the_sentence_does_not_make_a_name(src, dst, text, expected):
    assert convert(text, src, dst) == expected


@pytest.mark.parametrize("src, dst", PATHS)
@pytest.mark.parametrize("text", ["Avenida Fim de Maio", "Praça Final de Maio"])
def test_street_opening_the_text_keeps_the_month_capital(src, dst, text):
    assert convert(text, src, dst) == text
