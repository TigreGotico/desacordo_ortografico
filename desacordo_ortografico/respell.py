"""The AO1990 conversions as orthography2ipa respell fragments, one fragment per edge.

The fragment follows section 3.2.1 of the o2i IR v1 (``docs/ir/o2i-ir-v1.md`` in
orthography2ipa): ``words`` is an exact lookup on the casefolded word, and a hit skips
the ``rewrite`` rows. Each value is the casefolded :func:`convert` output of its key.

The scope is every word that a word-level step of the forward ``ao1990_pt`` edge holds:
the AO1990 pt-PT rows of ``data/spelling.json`` with their regular plurals and -ar verb
forms, the Base IV and differential-accent lists, and every word of the word set that a
rewrite row reaches. Three regular rules are rewrite rows. A word of the scope whose
convert output the rows do not give gets a ``words`` entry, also when the output is the
word itself. The edges are :data:`EDGES`: pt_1973 -> ao1990-pt, br_1971 -> ao1990-br and
ao1990-br -> br_1971. The br forward scope is the same without the Base IV lists. The
backward edge has no rule: its scope is the ``ao1990-br`` cells of the table and their
-ar verb forms, and :func:`build` counts the forward words that it does not restore.
Run ``python -m desacordo_ortografico.respell [SOURCE TARGET]`` to print a fragment.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from typing import Dict, Iterator, List, Mapping, Tuple

from . import rules
from .convert import convert
from .lexicon import Lexicon, get_lexicon

SOURCE, TARGET = "pt_1973", "ao1990-pt"

_V = rules._VOWELS
_C = f"[^{_V}\\-'’]"  # a non-vowel inside one part of a hyphenated or elided word
_END = "(?:[-'’]|$)"  # the end of the part
_DIPHTHONG = (f"(?={_C}*[{_V}]+{_C}*{_END})"  # exactly one syllable follows
              f"(?!{_C}*[{_V}]*(?:ea|eo|ia|ie|io|oa|ua|uo)s?{_END})"  # Base XI 1º b
              f"(?!{_C}*[{_V}]+{_C}*(?:[lnrx]|ps){_END})")  # Base IX 2º a
_IX_3 = "AO1990 Base IX 3º (ideia, jiboia): rules.ao1990_drop_diphthong_accent"

#: The regular rules of the forward edge, in the order of the edge's steps.
REWRITE: List[Dict[str, str]] = [
    {"pattern": "(?<=[gqaeiouáàâãéêíóôõú])ü", "template": "u",
     "source": "AO1990 Base XIV 1º (trema): rules.ao1990_drop_trema"},
    {"pattern": "(?<=[aeiouáàâãéêíóôõú])ï", "template": "i",
     "source": "AO1990 Base XIV 1º (trema): rules.ao1990_drop_trema"},
    {"pattern": "éi" + _DIPHTHONG, "template": "ei", "source": _IX_3},
    {"pattern": "ói" + _DIPHTHONG, "template": "oi", "source": _IX_3},
    {"pattern": "ôo", "template": "oo", "source": "AO1990 Base IX 8º (voo): rules.ao1990_drop_hiatus_accent"},
    {"pattern": "êem", "template": "eem", "source": "AO1990 Base IX 7º (leem): rules.ao1990_drop_hiatus_accent"},
    {"pattern": "(?<=[gq])ú(?=[ei])", "template": "u",
     "source": "AO1990 Base X 7º (averigue, enxague): rules.ao1990_drop_gu_qu_acute"},
]

#: The steps of the edge that a respell fragment cannot hold, with the reason.
UNSUPPORTED: Dict[str, str] = {
    "hyphen-lexical": "a value of more than one token (hei-de -> hei de) waits for o2i#2899",
    "hyphenated-words": "a word with a hyphen is more than one o2i token; "
                        "the prefix join and the per-element rules of convert() read it whole",
    "acronyms": "convert() keeps a word in capitals that is no word (IPTU); respell casefolds every word",
    "open-verb-forms": "an -ar verb form is exported for the rows of the tables only; "
                       "convert() also reads a form it builds from a row at run time",
}

_AO = "AO1990 (Papers: acordo-ortografico-1990-portal.md)"

#: The rows of the br_1971 -> ao1990-br edge: the rules of :data:`REWRITE`, each with the
#: paragraph and the line of the saved AO1990 text that states it.
REWRITE_BR: List[Dict[str, str]] = [
    {"pattern": REWRITE[0]["pattern"], "template": "u",
     "source": f"{_AO} Base XIV 1º, line 103 (aguentar, frequentar, tranquilo; "
               "mülleriano keeps the trema): rules.ao1990_drop_trema"},
    {"pattern": REWRITE[1]["pattern"], "template": "i",
     "source": f"{_AO} Base XIV 1º, line 103 (the trema is suppressed in every Portuguese word): "
               "rules.ao1990_drop_trema"},
    {"pattern": REWRITE[2]["pattern"], "template": "ei",
     "source": f"{_AO} Base IX 3º, line 77 (assembleia, ideia): rules.ao1990_drop_diphthong_accent"},
    {"pattern": REWRITE[3]["pattern"], "template": "oi",
     "source": f"{_AO} Base IX 3º, line 77 (heroico, jiboia): rules.ao1990_drop_diphthong_accent"},
    {"pattern": "ôo", "template": "oo",
     "source": f"{_AO} Base IX 8º, line 82 (enjoo, voo): rules.ao1990_drop_hiatus_accent"},
    {"pattern": "êem", "template": "eem",
     "source": f"{_AO} Base IX 7º, line 81 (creem, leem): rules.ao1990_drop_hiatus_accent"},
    {"pattern": REWRITE[6]["pattern"], "template": "u",
     "source": f"{_AO} Base X 7º, line 92 (averigue, enxague): rules.ao1990_drop_gu_qu_acute"},
]

UNSUPPORTED_BR: Dict[str, str] = dict(UNSUPPORTED)

#: The words of ao1990-br that convert() does not take back to br_1971, by the reason.
UNSUPPORTED_BACK: Dict[str, str] = {
    **UNSUPPORTED_BR,
    "ambiguous-trema": "AO1990 Base XIV 1º (line 103) drops the trema; only a gu or qu that was said "
                       "had it (aguentar, but not guerra), so no rule restores it",
    "ambiguous-accent": "AO1990 Base IX 3º, 7º, 8º (lines 77, 81, 82) drop the accent of ei, oi, eem, oo; "
                        "convert() restores it from the table only",
    "ambiguous-differential": "AO1990 Base IX 9º (line 83) drops the differential accent: "
                              "para is pára or para, so convert() keeps it",
    "ambiguous-table": "convert() does not give back the old form of this table row",
}

_SPLIT = re.compile(r"[-\s]")


def apply(fragment: Mapping, word: str) -> str:
    """The respell step of section 3.2.1 on ``word``, with Python ``re`` as section 5.2 says."""
    part = fragment["respell"]
    key = unicodedata.normalize("NFC", word.casefold())
    if key in part["words"]:
        return part["words"][key]
    spelled = key
    for row in part["rewrite"]:
        spelled = re.sub(row["pattern"], row["template"], spelled)
    return word if spelled == key else spelled


def _ar_forms(table: Mapping[str, str]) -> Iterator[str]:
    for old, new in table.items():
        if old.endswith("ar") and new.endswith("ar"):
            stem = old[:-2]
            for ending in rules._AR_ENDINGS:
                yield stem + ending
                if ending[0] == "e":
                    for before_e, base in rules._STEM_BEFORE_E:
                        if stem.endswith(base):
                            yield stem[:len(stem) - len(base)] + before_e + ending


def _forward_scope(lex: Lexicon, table: Mapping[str, str], plural: Mapping[str, str],
                   rewrite: List[Dict[str, str]], base_iv: bool) -> List[str]:
    words = set(plural) | set(_ar_forms(table))
    if base_iv:
        words |= set(lex.base_iv_drop) | set(_ar_forms(lex.base_iv_drop))
    words |= set(lex.differential_dropped) | set(lex.hyphen_dropped_plural)
    probe = {"respell": {"rewrite": rewrite, "words": {}}}
    words |= {w for w in lex.wordset if apply(probe, w) != w}
    return sorted(words)


#: Each edge: (langs, rewrite rows, unsupported steps). The pt-PT edge is the default.
EDGES = {
    (SOURCE, TARGET): (["pt-PT"], REWRITE, UNSUPPORTED),
    ("br_1971", "ao1990-br"): (["pt-BR"], REWRITE_BR, UNSUPPORTED_BR),
    ("ao1990-br", "br_1971"): (["pt-BR"], [], UNSUPPORTED_BACK),
}


def scope(lex: Lexicon, edge: Tuple[str, str] = (SOURCE, TARGET)) -> List[str]:
    """Every word the fragment of ``edge`` answers for, sorted."""
    if edge == (SOURCE, TARGET):
        return _forward_scope(lex, lex.ao_pt_old2new, lex.ao_pt_old2new_plural, REWRITE, True)
    if edge == ("br_1971", "ao1990-br"):
        return _forward_scope(lex, lex.ao_br_old2new, lex.ao_br_old2new_plural, REWRITE_BR, False)
    if edge == ("ao1990-br", "br_1971"):
        return sorted(set(lex.ao_br_new2old) | set(_ar_forms(lex.ao_br_new2old))
                      | set(lex.hyphen_dropped_reverse))
    raise ValueError(f"no respell fragment for the edge {edge!r}; the edges are {sorted(EDGES)}")


_TREMA_SPOT = re.compile("[gq]u[ei]")
_ACCENT_SPOT = re.compile(f"[eo]i{_DIPHTHONG}|eem|oo")


def _not_restored(lex: Lexicon, exported: List[str]) -> Dict[str, List[str]]:
    """The words that the ao1990-br -> br_1971 fragment cannot restore, by reason.

    A br_1971 word of the forward scope whose ao1990-br form convert() does not take back
    is ``ambiguous-differential`` or ``ambiguous-table``. A word of the ao1990-br word set
    outside the table that convert() keeps, where a forward rule could have removed a
    trema or an accent, is ``ambiguous-trema`` or ``ambiguous-accent``.
    """
    found: Dict[str, List[str]] = {name: [] for name in UNSUPPORTED_BACK if name.startswith("ambiguous")}
    forms = set(lex.ao_br_old2new_plural) | set(_ar_forms(lex.ao_br_old2new))
    for old in _forward_scope(lex, lex.ao_br_old2new, lex.ao_br_old2new_plural, REWRITE_BR, False):
        new = convert(old, "br_1971", "ao1990-br")
        if new == old or _SPLIT.search(old) or convert(new, "ao1990-br", "br_1971") == old:
            continue
        name = "ambiguous-differential" if old in lex.differential_dropped else "ambiguous-table"
        if name == "ambiguous-table" and old not in forms:
            raise AssertionError(f"{old} is outside the table and the differential list")
        found[name].append(old)
    taken = set(exported)
    for word in sorted(lex.wordset - taken):
        for name, spot in (("ambiguous-trema", _TREMA_SPOT), ("ambiguous-accent", _ACCENT_SPOT)):
            if spot.search(word) and convert(word, "ao1990-br", "br_1971") == word:
                found[name].append(word)
    return found


def build(lex: Lexicon = None, edge: Tuple[str, str] = (SOURCE, TARGET)
          ) -> Tuple[dict, Dict[str, List[str]]]:
    """The fragment of ``edge``, and the words it leaves out, by step of its unsupported list.

    For the backward edge, the ``ambiguous-*`` steps hold the br_1971 words whose
    ao1990-br form convert() does not take back.
    """
    lex = lex or get_lexicon()
    if edge not in EDGES:
        raise ValueError(f"no respell fragment for the edge {edge!r}; the edges are {sorted(EDGES)}")
    langs, rewrite, unsupported = EDGES[edge]
    rows: Dict[str, str] = {}
    left_out: Dict[str, List[str]] = {name: [] for name in unsupported}
    probe = {"respell": {"rewrite": rewrite, "words": {}}}
    hyphen_keys = lex.hyphen_dropped_reverse if edge[0] == "ao1990-br" else lex.hyphen_dropped_plural
    for word in scope(lex, edge):
        value = unicodedata.normalize("NFC", convert(word, *edge).casefold())
        if _SPLIT.search(word) or _SPLIT.search(value):
            name = "hyphen-lexical" if word in hyphen_keys else "hyphenated-words"
            left_out[name].append(word)
        elif apply(probe, word) != value:
            rows[word] = value
    if edge == ("ao1990-br", "br_1971"):
        left_out.update(_not_restored(lex, list(rows)))
    fragment = {
        "ir_version": 1,
        "langs": langs,
        "respell": {"words": rows, "rewrite": rewrite},
        "unsupported": sorted(f"{name}: {reason}" for name, reason in unsupported.items()),
    }
    if langs == ["pt-BR"]:
        fragment["unsupported"] = sorted(
            f"{name}: {reason}" + ("" if name in ("acronyms", "open-verb-forms")
                                   else f" ({len(left_out[name])} words)")
            for name, reason in unsupported.items())
    return fragment, left_out


if __name__ == "__main__":
    edge = tuple(sys.argv[1:3]) if len(sys.argv) > 2 else (SOURCE, TARGET)
    json.dump(build(edge=edge)[0], sys.stdout, ensure_ascii=False, indent=1, sort_keys=True)
    sys.stdout.write("\n")
