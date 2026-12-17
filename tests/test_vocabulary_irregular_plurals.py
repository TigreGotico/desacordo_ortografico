import pytest
import tugalex

from desacordo_ortografico import convert_vocabulary

BR_PT = ("pt-BR", "pt-PT")
PT_BR = ("pt-PT", "pt-BR")

# A pair with a `plural` object uses it in place of the regular plural rule.
IRREGULAR_PLURALS = [
    ("Os caminhões chegaram.", BR_PT, "Os camiões chegaram."),
    ("Dois caminhões.", BR_PT, "Dois camiões."),
    ("Os cafés da manhã são caros.", BR_PT, "Os pequenos-almoços são caros."),
    ("Os goleiros caíram.", BR_PT, "Os guarda-redes caíram."),
    ("Os camiões chegaram.", PT_BR, "Os caminhões chegaram."),
    ("Dois camiões.", PT_BR, "Dois caminhões."),
    ("Os pequenos-almoços são caros.", PT_BR, "Os cafés da manhã são caros."),
    ("Os guarda-redes caíram.", PT_BR, "Os goleiros caíram."),
    ("O guarda-redes caiu.", PT_BR, "O goleiro caiu."),
    ("O goleiro caiu.", BR_PT, "O guarda-redes caiu."),
    ("guarda-redes", PT_BR, "goleiro"),
]


@pytest.mark.parametrize("text, lects, expected", IRREGULAR_PLURALS)
def test_irregular_plural(text, lects, expected):
    assert convert_vocabulary(text, *lects) == expected


# A source word with both genders and a target with one: a chain of the other gender stays as written.
COMMON_GENDER = [
    ("A guarda-redes caiu.", PT_BR, "A guarda-redes caiu."),
    ("As guarda-redes caíram.", PT_BR, "As guarda-redes caíram."),
    ("Uma guarda-redes nova.", PT_BR, "Uma guarda-redes nova."),
    ("A carteirista fugiu.", PT_BR, "A punguista fugiu."),
    ("A punguista fugiu.", BR_PT, "A carteirista fugiu."),
    ("Ela própria o guarda-redes viu.", PT_BR, "Ela própria o goleiro viu."),
    ("Nenhuma guarda-redes.", PT_BR, "Nenhuma guarda-redes."),
    # "a" before the word reads as a feminine article, so the word stays
    ("Deu a bola a guarda-redes", PT_BR, "Deu a bola a guarda-redes"),
]


@pytest.mark.parametrize("text, lects, expected", COMMON_GENDER)
def test_common_gender_guard(text, lects, expected):
    assert convert_vocabulary(text, *lects) == expected


def test_common_gender_false_friend(monkeypatch):
    monkeypatch.setattr(tugalex, "false_friend_gender", lambda *args: ("mf", "m"))
    assert convert_vocabulary("A banheiro caiu.", *BR_PT) == "A banheiro caiu."
    assert convert_vocabulary("O banheiro caiu.", *BR_PT) == "O casa de banho caiu."


# A false friend takes the plural that tugalex stores for its equivalent, then the regular plural.
FALSE_FRIEND_PLURALS = [
    ("Os pedestres esperam.", BR_PT, "Os peões esperam."),
    ("Vi dois pedestres.", BR_PT, "Vi dois peões."),
    ("Comprei dois abacaxis.", BR_PT, "Comprei dois ananases."),
    ("As garotas chegaram.", BR_PT, "As raparigas chegaram."),
    ("As pedestres esperam.", BR_PT, "As pedestres esperam."),
    ("Vias pedestres.", BR_PT, "Vias pedestres."),
    ("Faixa de pedestres.", BR_PT, "Passadeira."),
    ("O pedestre atravessou.", BR_PT, "O peão atravessou."),
]


@pytest.mark.parametrize("text, lects, expected", FALSE_FRIEND_PLURALS)
def test_false_friend_plural(text, lects, expected):
    assert convert_vocabulary(text, *lects) == expected
