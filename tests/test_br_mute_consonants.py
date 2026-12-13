"""Toward pt-BR, a c or p that Brazil does not say goes, whatever the feature group.

The 1943 Formulário (IV, 16, abl-formulario-ortografico-1943.md in the papers library):
"Não se escrevem as consoantes que se não proferem: ... diretor, ... ótimo, e não ...
director, ... optimo". The VOLP lists "efetivo adj. s.m.; no efectivo" (row efetivo of
data/volp_ao1990_br.json), so a bare form with no VOLP dual goes too. A c or p
that Brazil says stays (recepção, aspecto, contacto, facto).

BR_GROUP is the feature group of the tugaphone spelling step, which leaves out `volp`.
"""
import pytest

from desacordo_ortografico import convert, get_lexicon

BR_GROUP = frozenset({"1911-word-map", "base-iv", "initial-sc", "hyphen-lexical"})


@pytest.mark.parametrize("source, features", [
    ("etymological", None), ("etymological", BR_GROUP), ("pt_1973", None)])
@pytest.mark.parametrize("old, new", [
    ("efectivo", "efetivo"),  # VOLP: efetivo adj. s.m.; no efectivo
    ("efectivos", "efetivos"),
    ("óptimo", "ótimo"),  # Formulário 1943, IV, 16
    ("óptimos", "ótimos"),
    ("óptima", "ótima"),
    ("colectivo", "coletivo"),
    ("afecto", "afeto"),
    ("excepto", "exceto"),
    ("abstracta", "abstrata"),  # VOLP: abstrato adj. s.m.; no abstracto
    ("objectivos", "objetivos"),
    ("actor", "ator"),
    ("acção", "ação"),
    ("exacto", "exato"),
])
def test_a_mute_consonant_goes(old, new, source, features):
    assert convert(old, source, "ao1990-br", features=features) == new


@pytest.mark.parametrize("features", [None, BR_GROUP])
@pytest.mark.parametrize("word", ["recepção", "aspecto", "espectador", "contacto", "facto"])
def test_a_consonant_that_brazil_says_stays(word, features):
    assert convert(word, "etymological", "ao1990-br", features=features) == word


def test_the_feminine_needs_a_word_or_an_adjective_row():
    table = get_lexicon().base_iv_drop_br
    assert "tecta" not in table and "adoçãa" not in table
    assert "adjectivaçãa" not in table and "adjecçãa" not in table
    assert table["abstractiva"] == "abstrativa"
