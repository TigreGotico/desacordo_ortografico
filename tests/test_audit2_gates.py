"""Strict xfails for audited defects. Expected values come from the cited legal texts."""
import pytest

from desacordo_ortografico import convert


def gate(issue, why):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue {issue}: {why}")


# Lei 5.765/1971 (Brazil) and the Portuguese decree of 1 February 1973 (saved on
# portal-acordo-ortografico-1945.md): the grave on the subtonic syllable of -mente
# derivatives is abolished.
A_WORDS = [
    ("ràpidamente", "rapidamente"),
    ("càlidamente", "calidamente"),
    ("diàriamente", "diariamente"),
    ("agradàvelmente", "agradavelmente"),
    # the 1973 decree page names pràticamente as the form still written in Portugal
    ("pràticamente", "praticamente"),
    ("fàcilmente", "facilmente"),
    ("àvidamente", "avidamente"),
]


@gate(174, "grave a kept on -mente adverbs (Lei 5.765/1971)")
@pytest.mark.parametrize("word,expected", A_WORDS)
def test_subtonic_grave_dropped_br(word, expected):
    assert convert(word, "br_1943", "br_1971") == expected


@gate(174, "grave a kept on -mente adverbs (1973 decree, saved on the 1945 Portal page)")
@pytest.mark.parametrize("dst", ["pt_1973", "ao1990-pt"])
@pytest.mark.parametrize("word,expected", A_WORDS)
def test_subtonic_grave_dropped_pt(word, expected, dst):
    assert convert(word, "pt_1945", dst) == expected


# Formulário 1943 prints "de acôrdo com" and "desacôrdo"; Lei 5.765/1971 abolishes the
# differential circumflex where an open homograph exists. The open homographs are in the
# 1943 PVOLP OCR (abl-pequeno-vocabulario-ortografico-1943.ocr.txt): "acordar, v. Pres.
# ind.: acordo ..." (line 3183) and "desacordar, v. Pres. ind.: desacordo ..." (line 26176).
# The OCR loses the circumflex on some headwords.
@pytest.mark.parametrize("word,expected", [("acôrdo", "acordo"), ("desacôrdo", "desacordo")])
def test_br_differential_circumflex_dropped(word, expected):
    assert convert(word, "br_1943", "br_1971") == expected


# Lei 5.765/1971 abolishes the differential circumflex where an open homograph exists. The
# ABL Pequeno Vocabulário Ortográfico of 1943 prints each word below with the accent, and
# its homograph without it: "gôsto, s. m. Pl.: gostos (ô). / Cf. gosto, do v. gostar."
DIFFERENTIAL_1943 = [
    ("gôsto", "gosto"),
    ("sêde", "sede"),
    ("sêdes", "sedes"),
    ("sêlo", "selo"),
    ("ôvo", "ovo"),
    ("fôrça", "força"),
    ("fôrças", "forças"),
    ("têrmo", "termo"),
    ("interêsse", "interesse"),
]


@pytest.mark.parametrize("dst", ["br_1971", "ao1990-br"])
@pytest.mark.parametrize("word,expected", DIFFERENTIAL_1943)
def test_br_differential_circumflex_of_the_vocabulary_dropped(word, expected, dst):
    assert convert(word, "br_1943", dst) == expected


# The law keeps pôde. The other words have a closed vowel and no open homograph, or an
# accent that marks the stressed syllable.
@pytest.mark.parametrize("word", ["pôde", "pôr", "português", "avô", "três", "ciência", "êmulo", "lôbrego"])
def test_br_other_circumflex_stays(word):
    assert convert(word, "br_1943", "br_1971") == word


@gate(176, "enclitic verb forms keep c/p")
@pytest.mark.parametrize("word,expected", [("adoptá-lo", "adotá-lo"), ("afectá-los", "afetá-los")])
def test_enclitic_forms(word, expected):
    assert convert(word, "pt_1945", "ao1990-pt") == expected


@pytest.mark.parametrize("text", ["The actual director of the factory", "El director actual de la sección"])
def test_foreign_text_unchanged(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


@pytest.mark.parametrize(
    "text",
    ["Leio O Primeiro de Janeiro.", "Rio de Janeiro e O Estado de São Paulo"],
)
def test_month_in_proper_name_kept(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


@gate(182, "expected value from the current-norm toponym list; 1911 text not checked")
def test_philadelphia_1911():
    assert convert("Philadelphia", "etymological", "reforma_1911") == "Filadélfia"
