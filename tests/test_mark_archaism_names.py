"""tools/mark_archaism_names.py gives the committed spelling table again from the table
without its name markers (#151, #153).

The unmarked table has no ``name`` and ``common`` keys, no marker sentence in ``_about``
and no Wikidata entry in ``_sources``. The script reads the tugalex given-name list.
"""
import json
import sys
from pathlib import Path

import tugalex

import desacordo_ortografico

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import mark_archaism_names as names_step  # noqa: E402

_TABLE = Path(desacordo_ortografico.__file__).parent / "data" / "spelling.json"
_GIVEN_NAMES = Path(tugalex.__file__).parent / "data" / "given_names.csv.gz"


def _unmarked(committed: str) -> str:
    about = " " + json.dumps(names_step.ABOUT, ensure_ascii=False)[1:-1]
    source = f"\n    {json.dumps(names_step.SOURCE, ensure_ascii=False)},"
    return (committed.replace('"name": true, ', "").replace('"common": true, ', "")
            .replace(about, "", 1).replace(source, "", 1))


def test_marker_step_rebuilds_the_committed_table(tmp_path):
    committed = _TABLE.read_text(encoding="utf-8")
    unmarked = _unmarked(committed)
    assert names_step.SOURCE not in unmarked and '"name": true' not in unmarked
    out = tmp_path / "spelling.json"
    out.write_text(unmarked, encoding="utf-8")
    names_step.main(str(_GIVEN_NAMES), out)
    assert out.read_text(encoding="utf-8") == committed


def test_marker_step_leaves_the_committed_table_unchanged(tmp_path):
    committed = _TABLE.read_text(encoding="utf-8")
    out = tmp_path / "spelling.json"
    out.write_text(committed, encoding="utf-8")
    names_step.main(str(_GIVEN_NAMES), out)
    assert out.read_text(encoding="utf-8") == committed


def test_marker_counts():
    rows = [r for r in json.loads(_TABLE.read_text(encoding="utf-8"))["rows"]
            if r["source"].startswith(names_step.ARCHAISMS)]
    assert (sum(r.get("name") is True for r in rows), sum(r.get("common") is True for r in rows)) == (117, 54)
