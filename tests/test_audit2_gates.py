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
@gate(175, "differential circumflex kept on br_1943 -> br_1971 (open homograph in the PVOLP OCR)")
@pytest.mark.parametrize("word,expected", [("acôrdo", "acordo"), ("desacôrdo", "desacordo")])
def test_br_differential_circumflex_dropped(word, expected):
    assert convert(word, "br_1943", "br_1971") == expected


# AO1990 Base VIII 1.º b): "As formas verbais oxítonas, quando conjugadas com os pronomes
# clíticos lo(s) ou la(s)" lose the final -r, -s or -z: "adorá-lo(s) [de adorar-lo(s)]",
# "habita-la(s)-iam [de habitar-la(s)-iam]". Base XVII 1.º keeps the hyphens: "amá-lo-ei".
# Each verb drops its mute consonant as its infinitive does (Base IV 1.º b).
ENCLITIC = [
    ("adoptá-lo", "adotá-lo"),
    ("afectá-los", "afetá-los"),
    ("projectá-la", "projetá-la"),
    ("seleccioná-las", "selecioná-las"),
    ("reflecti-lo", "refleti-lo"),
    ("adoptá-lo-ia", "adotá-lo-ia"),
    ("adoptá-lo-emos", "adotá-lo-emos"),
    ("adoptámo-lo", "adotámo-lo"),
    ("Adoptá-lo", "Adotá-lo"),
]


@gate(176, "enclitic verb forms keep c/p")
@pytest.mark.parametrize("src", ["pt_1945", "pt_1973"])
@pytest.mark.parametrize("word,expected", ENCLITIC)
def test_enclitic_forms(word, expected, src):
    assert convert(word, src, "ao1990-pt") == expected


@gate(176, "enclitic verb forms keep c/p")
@pytest.mark.parametrize("word,expected", [("adoptá-lo", "adotá-lo"), ("projectá-la", "projetá-la")])
def test_enclitic_forms_br(word, expected):
    assert convert(word, "pt_1973", "ao1990-br") == expected


# Base IV 1.º a) keeps a pronounced consonant, 1.º c) leaves a dual as written, and the
# older norm keeps every consonant.
@pytest.mark.parametrize("word,src,dst", [
    ("optá-lo", "pt_1973", "ao1990-pt"),
    ("raptá-la", "pt_1973", "ao1990-pt"),
    ("adaptá-los", "pt_1973", "ao1990-pt"),
    ("contactá-lo", "pt_1973", "ao1990-pt"),
    ("contatá-lo", "ao1990-br", "ao1990-pt"),
    ("detectá-lo", "pt_1973", "ao1990-br"),
    ("adoptá-lo", "pt_1945", "pt_1973"),
])
def test_enclitic_forms_that_stay(word, src, dst):
    assert convert(word, src, dst) == word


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
