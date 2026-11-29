"""The backward passes write ele, dele, nele and aquele as pre-1911 and 1911 print writes them.

The Formulário Ortográfico de 1943, rule 14.ª, writes the differential circumflex on "aquêle,
aquêles (adj. ou pron. dem.) e aquele, aqueles (v.)", "dêle, dêles (contr. da prep. de com o pron.
pess. êle, êles) e dele, deles (v.)" and "nêle, nêles (contr. da prep. em com o pron. pess. êle,
êles) e nele, neles (s.m.)". Lei 5.765 of 1971 abolished "o acento circunflexo diferencial na letra
e e na letra o da sílaba tônica das palavras homógrafas". The accent belongs to br_1943 only.

No norm governs pre-1911 print, so usage decides. Bare / accented counts in 13 pre-1911 Project
Gutenberg books: elle 4203 / êle 0, aquelle 1201 / aquêle 0, delle 78 / dêle 0, nelle 26 / nêle 0.
Eça de Queirós, Contos (Chardron, 1913, pg31347), printed in the 1911 spelling: êle 272, dêle 34,
aquele 82 / aquêle 0, nele 6 / nêle 0.
"""
import pytest

from desacordo_ortografico import convert

ETYMOLOGICAL = {"ele": "elle", "aquele": "aquelle", "dele": "delle", "nele": "nelle"}
REFORMA_1911_FROM_BR = {"ele": "êle", "aquele": "aquele", "dele": "dêle", "nele": "nele"}


@pytest.mark.parametrize("source", ["ao1990-br", "br_1971", "ao1990-pt"])
@pytest.mark.parametrize("word,expected", ETYMOLOGICAL.items())
def test_etymological_writes_the_geminate_without_the_circumflex(word, expected, source):
    assert convert(word, source, "etymological") == expected


@pytest.mark.parametrize("source", ["ao1990-br", "br_1971"])
@pytest.mark.parametrize("word,expected", REFORMA_1911_FROM_BR.items())
def test_reforma_1911_follows_the_1913_print(word, expected, source):
    assert convert(word, source, "reforma_1911") == expected


@pytest.mark.parametrize("word", ["êle", "aquêle", "dêle", "nêle"])
def test_br_1943_keeps_the_circumflex(word):
    assert convert(word.replace("ê", "e"), "ao1990-br", "br_1943") == word
