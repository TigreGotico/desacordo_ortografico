"""Rows of the spelling table that spell a given name carry ``"name": true``.

AO1990 Base XXI 1 lets each person keep the spelling of the name in a signature, so a
caller needs to know which archaism rows can spell a name. The given names are the
Wikidata given-name items (CC0). A value that is also in the word set gets ``common`` too.
"""
import json
from pathlib import Path

import pytest

import desacordo_ortografico

_TABLE = Path(desacordo_ortografico.__file__).parent / "data" / "spelling.json"


def _archaisms():
    rows = json.loads(_TABLE.read_text(encoding="utf-8"))["rows"]
    return {r["form"]: r for r in rows if r["source"].startswith("tugalex archaisms.csv")}


@pytest.mark.parametrize("form, value", [
    ("luiz", "luís"), ("thomaz", "tomás"), ("esther", "ester"), ("thereza", "teresa"), ("christovão", "cristóvão"),
])
def test_name_row_carries_the_marker(form, value):
    row = _archaisms()[form]
    assert (row["value"], row.get("name")) == (value, True)


@pytest.mark.parametrize("form, value", [
    ("ricco", "rico"), ("bella", "bela"), ("crystal", "cristal"), ("roza", "rosa"), ("luiz", "luís"),
])
def test_name_that_is_also_a_word_is_marked_common(form, value):
    row = _archaisms()[form]
    assert (row["value"], row.get("name"), row.get("common")) == (value, True, True)


def test_marked_row_counts():
    rows = _archaisms().values()
    assert sum(r.get("name") is True for r in rows) == 117
    assert sum(r.get("common") is True for r in rows) == 54
    assert all(r.get("name") for r in rows if r.get("common"))
