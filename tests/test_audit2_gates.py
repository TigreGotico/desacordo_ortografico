"""Strict xfails for audited defects. Expected values come from the cited legal texts."""
import json
from pathlib import Path

import pytest

from desacordo_ortografico import convert, detect

DATA = Path(__file__).parent.parent / "desacordo_ortografico" / "data"


def gate(issue, why):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"issue {issue}: {why}")


# Lei 5.765/1971: grave on the subtonic syllable of -mente / z-suffix derivatives is abolished
A_WORDS = [
    ("ràpidamente", "rapidamente"),
    ("càlidamente", "calidamente"),
    ("suàvemente", "suavemente"),
    ("fàcilmente", "facilmente"),
    ("àvidamente", "avidamente"),
    ("pàzinho", "pazinho"),
    ("nàzinho", "nazinho"),
    ("tàzinha", "tazinha"),
]


@gate(174, "grave a kept on -mente/-zinho words")
@pytest.mark.parametrize("src,dst", [("pt_1945", "ao1990-pt"), ("pt_1945", "pt_1973"), ("br_1943", "br_1971")])
@pytest.mark.parametrize("word,expected", A_WORDS)
def test_subtonic_grave_dropped(word, expected, src, dst):
    assert convert(word, src, dst) == expected


@gate(175, "differential circumflex kept on br_1943 -> br_1971")
@pytest.mark.parametrize("word,expected", [("acôrdo", "acordo"), ("sêde", "sede"), ("ôvo", "ovo"), ("sêlo", "selo")])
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


@gate(177, "detect reports a Portuguese norm for Spanish")
def test_detect_spanish_is_not_portuguese():
    assert detect("El director actual de la sección").confidence < 0.5


@gate(178, "month lowercased inside a proper name")
@pytest.mark.parametrize(
    "text",
    ["Leio O Primeiro de Janeiro.", "Rio de Janeiro e O Estado de São Paulo", "Rua 1.º de Maio"],
)
def test_month_in_proper_name_kept(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


@gate(179, "weekday keeps the capital")
def test_weekday_lowercase():
    out = convert("Na Segunda-feira, em Janeiro, fui.", "pt_1945", "ao1990-pt")
    assert out == "Na segunda-feira, em janeiro, fui."


@gate(180, "final stressed ê/ô kept in ao1990-pt")
@pytest.mark.parametrize(
    "word,expected",
    [("bebê", "bebé"), ("purê", "puré"), ("caratê", "caraté"), ("crochê", "croché"), ("metrô", "metro"), ("judô", "judo")],
)
def test_br_final_circumflex_to_pt(word, expected):
    assert convert(word, "ao1990-br", "ao1990-pt") == expected


@gate(181, "base_iv.json and spelling.json disagree on espectador")
def test_espectador_data_agree():
    base = json.loads((DATA / "base_iv.json").read_text())
    pt_pairs = {e["br"]: e["pt"] for e in base["dual"]}
    rows = json.loads((DATA / "spelling.json").read_text())["rows"]
    values = {r["value"] for r in rows
              if r["form"] == "espectador" and r["era"] == "pt_1973" and r["target"] == "ao1990-pt"}
    assert values == {pt_pairs["espectador"]}


@gate(182, "Filadélfia loses its accent")
def test_philadelphia_1911():
    assert convert("Philadelphia", "etymological", "reforma_1911") == "Filadélfia"
