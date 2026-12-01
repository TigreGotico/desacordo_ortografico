"""The spelling table is maintained by hand, so these checks guard its format.

Each row cites a source of ``_sources``, has the columns in the table order, and sits on
its own line, so that a change to a row is a one-line diff.
"""
import json
from pathlib import Path

import desacordo_ortografico

_TEXT = (Path(desacordo_ortografico.__file__).parent / "data" / "spelling.json").read_text(encoding="utf-8")
_TABLE = json.loads(_TEXT)
_KEY_ORDER = ("form", "era", "target", "value", "curated", "name", "common", "source")
_REQUIRED = {"form", "era", "target", "value", "curated", "source"}


def test_top_level_keys():
    assert list(_TABLE) == ["_about", "_sources", "_groups", "rows"]


def test_sources_are_unique():
    assert len(set(_TABLE["_sources"])) == len(_TABLE["_sources"])


def _row_is_well_formed(r):
    assert _REQUIRED <= set(r) <= set(_KEY_ORDER)
    assert list(r) == [k for k in _KEY_ORDER if k in r]
    assert all(isinstance(r[k], str) and r[k] for k in ("form", "era", "target", "value", "source"))
    assert isinstance(r["curated"], bool)
    assert all(r[k] is True for k in ("name", "common") if k in r)
    assert any(r["source"].startswith(s) for s in _TABLE["_sources"]), r["source"]


def test_rows_are_well_formed():
    bad = []
    for r in _TABLE["rows"]:
        try:
            _row_is_well_formed(r)
        except AssertionError:
            bad.append(r)
    assert bad == []


def test_one_row_per_line():
    start = _TEXT.index('  "rows": [\n') + len('  "rows": [\n')
    lines = _TEXT[start:].split("\n")
    assert lines[-3:] == ["  ]", "}", ""]
    rows = [json.loads(line.strip().rstrip(",")) for line in lines[:-3]]
    assert rows == _TABLE["rows"]
