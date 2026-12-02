"""Strict xfails for audited defects. Expected values come from the cited legal texts."""
import json
from pathlib import Path

import pytest

from desacordo_ortografico import convert, detect

DATA = Path(__file__).parent.parent / "desacordo_ortografico" / "data"


def gate(issue, why):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue {issue}: {why}")


# Lei 5.765/1971 (Brazil) and the Portuguese decree of 1 February 1973 (saved on
# portal-acordo-ortografico-1945.md): the grave on the subtonic syllable of -mente
# derivatives is abolished.
A_WORDS = [
    ("ràpidamente", "rapidamente"),
    ("càlidamente", "calidamente"),
    ("suàvemente", "suavemente"),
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
# differential circumflex where an open homograph exists (the homograph is the auditor's).
@gate(175, "differential circumflex kept on br_1943 -> br_1971 (open homograph unsourced)")
@pytest.mark.parametrize("word,expected", [("acôrdo", "acordo"), ("desacôrdo", "desacordo")])
def test_br_differential_circumflex_dropped(word, expected):
    assert convert(word, "br_1943", "br_1971") == expected


@gate(176, "enclitic verb forms keep c/p")
@pytest.mark.parametrize("word,expected", [("adoptá-lo", "adotá-lo"), ("afectá-los", "afetá-los")])
def test_enclitic_forms(word, expected):
    assert convert(word, "pt_1945", "ao1990-pt") == expected


@gate(177, "foreign text rewritten")
@pytest.mark.parametrize("text", ["The actual director of the factory", "El director actual de la sección"])
def test_foreign_text_unchanged(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


@gate(178, "month lowercased inside a proper name")
@pytest.mark.parametrize(
    "text",
    ["Leio O Primeiro de Janeiro.", "Rio de Janeiro e O Estado de São Paulo"],
)
def test_month_in_proper_name_kept(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


@gate(179, "weekday keeps the capital")
def test_weekday_lowercase():
    out = convert("Na Segunda-feira, em Janeiro, fui.", "pt_1945", "ao1990-pt")
    assert out == "Na segunda-feira, em janeiro, fui."


@gate(181, "base_iv.json and spelling.json disagree on espectador (expected form unsourced)")
def test_espectador_data_agree():
    base = json.loads((DATA / "base_iv.json").read_text())
    pt_pairs = {e["br"]: e["pt"] for e in base["dual"]}
    rows = json.loads((DATA / "spelling.json").read_text())["rows"]
    values = {r["value"] for r in rows
              if r["form"] == "espectador" and r["era"] == "pt_1973" and r["target"] == "ao1990-pt"}
    assert values == {pt_pairs["espectador"]}


@gate(182, "expected value from the current-norm toponym list; 1911 text not checked")
def test_philadelphia_1911():
    assert convert("Philadelphia", "etymological", "reforma_1911") == "Filadélfia"
