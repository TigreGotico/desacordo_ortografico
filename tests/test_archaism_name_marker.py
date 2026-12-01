"""Rows of the spelling table that spell a given name carry ``"name": true``.

AO1990 Base XXI 1 lets each person keep the spelling of the name in a signature, so a
caller needs to know which archaism rows are names. The given names are the Wikidata
given-name items (CC0); a value that is also a common word stays unmarked.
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
    ("thomaz", "tomás"), ("esther", "ester"), ("thereza", "teresa"), ("christovão", "cristóvão"),
])
def test_name_row_carries_the_marker(form, value):
    row = _archaisms()[form]
    assert (row["value"], row.get("name")) == (value, True)


@pytest.mark.parametrize("form, value", [
    ("ricco", "rico"), ("bella", "bela"), ("crystal", "cristal"), ("roza", "rosa"),
    ("luiz", "luís"),  # luís is also a common noun, the gold coin
])
def test_common_word_that_is_also_a_name_has_no_marker(form, value):
    row = _archaisms()[form]
    assert (row["value"], "name" in row) == (value, False)


def test_marked_row_count():
    assert sum(r.get("name") is True for r in _archaisms().values()) == 63
