"""A rebuild of the spelling table keeps the name markers of the archaism rows (#151).

The build writes the rows without the ``name`` and ``common`` keys, without the marker
sentence of ``_about`` and without the Wikidata entry of ``_sources``. Its last step,
``mark_names``, must give the committed table again: from the previous table, or from
the tugalex given-name list.
"""
import json
import sys
from pathlib import Path

import pytest
import tugalex

import desacordo_ortografico

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_spelling_table as build  # noqa: E402
import mark_archaism_names as names_step  # noqa: E402

_TABLE = Path(desacordo_ortografico.__file__).parent / "data" / "spelling.json"
_GIVEN_NAMES = Path(tugalex.__file__).parent / "data" / "given_names.csv.gz"


@pytest.fixture(scope="module")
def committed():
    return _TABLE.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def unmarked(committed):
    """The table as the build writes it before the marker step."""
    table = json.loads(committed)
    return {
        **table,
        "_about": table["_about"].replace(" " + names_step.ABOUT, ""),
        "_sources": [s for s in table["_sources"] if s != names_step.SOURCE],
        "rows": [{k: v for k, v in r.items() if k not in ("name", "common")} for r in table["rows"]],
    }


def test_unmarked_table_lacks_the_markers(unmarked, committed):
    assert build.dump(unmarked) != committed
    assert not any("name" in r for r in unmarked["rows"])


def test_rebuild_keeps_the_markers_of_the_previous_table(unmarked, committed):
    assert build.dump(build.mark_names(unmarked, json.loads(committed))) == committed


def test_rebuild_with_given_names_marks_the_same_rows(unmarked, committed):
    names = names_step.read_names(str(_GIVEN_NAMES))
    assert build.dump(build.mark_names(unmarked, names=names)) == committed


def test_marker_counts(committed):
    rows = [r for r in json.loads(committed)["rows"] if r["source"].startswith(names_step.ARCHAISMS)]
    assert (sum(r.get("name") is True for r in rows), sum(r.get("common") is True for r in rows)) == (117, 54)
