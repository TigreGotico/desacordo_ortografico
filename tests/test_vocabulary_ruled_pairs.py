"""The pairs that a native ruling admits, on the published tugalex data."""
import pytest

from desacordo_ortografico import convert_vocabulary


@pytest.mark.parametrize("text, expected", [
    ("Quero um sorvete de morango.", "Quero um gelado de morango."),
    ("Tomei dois sorvetes.", "Tomei dois gelados."),
    ("Bebi um suco de laranja.", "Bebi um sumo de laranja."),
    ("Os sucos naturais são bons.", "Os sumos naturais são bons."),
    ("Uma xícara de café.", "Uma chávena de café."),
    ("Duas xícaras de chá.", "Duas chávenas de chá."),
    ("Jogue na lixeira.", "Jogue no caixote do lixo."),
    ("As lixeiras da cozinha.", "Os caixotes do lixo da cozinha."),
])
def test_ruled_pairs_convert_from_pt_br(text, expected):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == expected


@pytest.mark.parametrize("text", [
    "O suco gástrico é ácido.",
    "O suco biliar é amargo.",
    "A lixeira municipal fica fora da cidade.",
    "Esvaziar a lixeira do computador.",
])
def test_shared_senses_stay_from_pt_br(text):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize("text", [
    "O café está gelado.",
    "Comi um gelado.",
    "Bebi um sumo de laranja.",
    "O sumo sacerdote falou.",
    "A lixeira municipal fechou.",
    "O caixote do lixo está cheio.",
])
def test_european_forms_stay_from_pt_pt(text):
    assert convert_vocabulary(text, "pt-PT", "pt-BR") == text


def test_chavena_converts_from_pt_pt():
    assert convert_vocabulary("Uma chávena de chá.", "pt-PT", "pt-BR") == "Uma xícara de chá."
