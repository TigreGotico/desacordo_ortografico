"""br_1943 -> br_1971 drops the hiatus trema and keeps the trema after g or q.

The 1943 Formulário, 43, Obs. 2.ª, allows the trema on a hiatus: "É lícito o emprego do
trema quando se quer indicar que um encontro de vogais não forma ditongo, mas hiato:
saüdade, vaïdade, (com quatro sílabas), etc." Lei n.º 5.765 of 1971, Art. 1.º: "fica
abolido o trema nos hiatos átonos". Rule 12.ª of the Formulário writes the trema on a
pronounced u after g or q (agüentar, freqüente, tranqüilo), and the law leaves it.
"""
import pytest

from desacordo_ortografico import convert

HIATUS = [("saüdade", "saudade"), ("saüdoso", "saudoso"), ("vaïdade", "vaidade")]


@pytest.mark.parametrize("old, new", HIATUS)
def test_1971_drops_the_hiatus_trema(old, new):
    assert convert(old, "br_1943", "br_1971") == new


@pytest.mark.parametrize("old, new", HIATUS)
def test_ao1990_drops_the_hiatus_trema(old, new):
    assert convert(old, "br_1943", "ao1990-br") == new
    assert convert(old, "br_1971", "ao1990-br") == new


def test_1971_keeps_the_case():
    assert convert("Saüdade e VAÏDADE", "br_1943", "br_1971") == "Saudade e VAIDADE"


@pytest.mark.parametrize("word", ["tranqüilo", "freqüente", "agüentar"])
def test_1971_keeps_the_trema_after_g_or_q(word):
    assert convert(word, "br_1943", "br_1971") == word


# AO1990 Base XIV 1º Obs.: "mülleriano, de Müller"
@pytest.mark.parametrize("target", ["br_1971", "ao1990-br"])
def test_derivative_of_a_foreign_name_keeps_the_trema(target):
    assert convert("mülleriano", "br_1943", target) == "mülleriano"


@pytest.mark.parametrize("word", ["saudade", "saudoso", "vaidade", "tranqüilo"])
def test_backward_adds_no_trema(word):
    assert convert(word, "br_1971", "br_1943") == word


# "nos hiatos átonos": a stressed ï or ü after a vowel is in a foreign word. The stress is
# on the last syllable of Anaïs, naïf and Saül, and on the ï of Raïssa (it ends in a).
@pytest.mark.parametrize("word", ["Anaïs", "naïf", "Raïssa"])
@pytest.mark.parametrize("path", [("br_1943", "br_1971"), ("br_1971", "ao1990-br"),
                                  ("pt_1973", "ao1990-pt"), ("reforma_1911", "pt_1945")])
def test_a_stressed_hiatus_trema_stays(word, path):
    assert convert(word, *path) == word


def test_1971_keeps_the_stressed_u_trema():
    assert convert("Saül", "br_1943", "br_1971") == "Saül"


# Acordo of 1945, Base XXVII: "O trema, sinal de diérese, é inteiramente suprimido em
# palavras portuguesas ou aportuguesadas. [...] abstrai-se de sinal especial, quer para
# distinguir, em sílaba átona, um i ou u de uma vogal da sílaba anterior"
@pytest.mark.parametrize("source", ["etymological", "reforma_1911"])
def test_1945_drops_the_unstressed_hiatus_trema(source):
    assert convert("vaïdade", source, "pt_1945") == "vaidade"


def test_feature_off_keeps_the_hiatus_trema():
    assert convert("saüdade", "br_1943", "br_1971", features={"differential-1971"}) == "saüdade"
