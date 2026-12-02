"""The Portal benchmark reads a pinned dataset revision and builds the right cases.

The rows below are quoted from the ILTEC Portal da Língua Portuguesa «Novo Acordo»
pages (saved as Papers/Languages/Portuguese/Orthography and Dictionaries/portal-novoacordo-*.html).
"""
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("portal_novoacordo", os.path.join(ROOT, "benchmark", "portal_novoacordo.py"))
bench = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bench)

PINNED = "d6851ce399b0b828540d316a8bc46fc25afbd2d5"


def _row(pt, br, nova, norm):
    return {"antiga_pt_1945": pt, "antiga_br_1943": br, "nova": nova, "norm": norm}


def test_revision_is_pinned_in_script_and_results():
    assert bench.REVISION == PINNED
    with open(os.path.join(ROOT, "benchmark", "results_portal.json"), encoding="utf-8") as f:
        assert json.load(f)["revision"] == PINNED


def test_quoted_rows_give_cases():
    # portal-novoacordo-all-a.html: «acção | ação | ação»
    assert list(bench.word_cases(_row("acção", "ação", ["ação"], "all"))) == [
        ("pt_1973->ao1990-pt", "pt_1973", "ao1990-pt", "acção", ["ação"]),
        ("ao1990-pt->pt_1973", "ao1990-pt", "pt_1973", "ação", ["acção"]),
        ("br_1971->ao1990-br", "br_1971", "ao1990-br", "ação", ["ação"]),
        ("ao1990-br->br_1971", "ao1990-br", "br_1971", "ação", ["ação"]),
    ]
    # portal-novoacordo-all-o.html: «óptimo | ótimo, óptimo | ótimo, óptimo»
    assert list(bench.word_cases(_row("óptimo", "ótimo, óptimo", ["ótimo", "óptimo"], "all"))) == [
        ("pt_1973->ao1990-pt", "pt_1973", "ao1990-pt", "óptimo", ["ótimo", "óptimo"]),
        ("br_1971->ao1990-br", "br_1971", "ao1990-br", "ótimo", ["ótimo", "óptimo"]),
        ("br_1971->ao1990-br", "br_1971", "ao1990-br", "óptimo", ["ótimo", "óptimo"]),
    ]
    # portal-novoacordo-pb-a.html: «angüina | anguina»
    assert list(bench.word_cases(_row(None, "angüina", ["anguina"], "pb"))) == [
        ("br_1971->ao1990-br", "br_1971", "ao1990-br", "angüina", ["anguina"]),
        ("ao1990-br->br_1971", "ao1990-br", "br_1971", "anguina", ["angüina"]),
    ]
    # portal-novoacordo-pe-a.html: «ad-rectal | ad-retal, ad-rectal»
    assert list(bench.word_cases(_row("ad-rectal", None, ["ad-retal", "ad-rectal"], "pe"))) == [
        ("pt_1973->ao1990-pt", "pt_1973", "ao1990-pt", "ad-rectal", ["ad-retal", "ad-rectal"]),
    ]
    # portal-novoacordo-formas.html: «pára | parar | para»
    cases = list(bench.verb_cases({"forma_antiga": "pára", "verbo": "parar", "forma_nova": "para"}))
    assert ("verbs pt_1973->ao1990-pt", "pt_1973", "ao1990-pt", "pára", ["para"]) in cases
    assert ("verbs ao1990-br->br_1971", "ao1990-br", "br_1971", "para", ["pára"]) in cases
    assert len(cases) == 4
