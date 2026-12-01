"""géiser keeps the accent of its diphthong at AO1990.

AO1990 Base IX 2 a) gives the acute to paroxytones with an open tonic vowel "que terminam em
-l, -n, -r, -x e -ps". Base IX 3 drops the accent of the diphthongs ei and oi of paroxytones.
The ABL VOLP lists "gêiser s.m.", and a search for "géiser" returns that entry: the word keeps
an accent on its diphthong.
"""
import pytest

from desacordo_ortografico import convert


@pytest.mark.parametrize("source, target", [
    ("pt_1973", "ao1990-pt"), ("pt_1945", "ao1990-pt"), ("ao1990-pt", "pt_1973"),
])
@pytest.mark.parametrize("text", ["O géiser jorra.", "Os géiseres jorram.", "O GÉISER JORRA."])
def test_pt_geiser_keeps_its_accent(text, source, target):
    assert convert(text, source, target) == text


@pytest.mark.parametrize("source, target", [("br_1971", "ao1990-br"), ("ao1990-br", "br_1971")])
def test_br_geiser_keeps_its_accent(source, target):
    assert convert("O gêiser jorra.", source, target) == "O gêiser jorra."
    assert convert("O géiser jorra.", source, target) != "O geiser jorra."


def test_the_other_ei_paroxytones_still_lose_the_accent():
    assert convert("A idéia do géiser.", "pt_1973", "ao1990-pt") == "A ideia do géiser."
