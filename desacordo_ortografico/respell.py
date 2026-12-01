"""The pt_1973 -> ao1990-pt conversion as an orthography2ipa respell fragment.

The fragment follows section 3.2.1 of the o2i IR v1 (``docs/ir/o2i-ir-v1.md`` in
orthography2ipa): ``words`` is an exact lookup on the casefolded word, and a hit skips
the ``rewrite`` rows. Each value is the casefolded :func:`convert` output of its key.

The scope is every word that a word-level step of the forward ``ao1990_pt`` edge holds:
the AO1990 pt-PT rows of ``data/spelling.json`` with their regular plurals and -ar verb
forms, the Base IV and differential-accent lists, and every word of the word set that a
rewrite row reaches. Three regular rules are rewrite rows. A word of the scope whose
convert output the rows do not give gets a ``words`` entry, also when the output is the
word itself. Run ``python -m desacordo_ortografico.respell`` to print the fragment.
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
    {"pattern": "éi" + _DIPHTHONG, "template": "ei", "source": _IX_3},
    {"pattern": "ói" + _DIPHTHONG, "template": "oi", "source": _IX_3},
    {"pattern": "ôo", "template": "oo", "source": "AO1990 Base IX (voo): rules.ao1990_drop_hiatus_accent"},
    {"pattern": "êem", "template": "eem", "source": "AO1990 Base IX (leem): rules.ao1990_drop_hiatus_accent"},
]

#: The steps of the edge that a respell fragment cannot hold, with the reason.
UNSUPPORTED: Dict[str, str] = {
    "hyphen-lexical": "a value of more than one token (hei-de -> hei de) waits for o2i#2899",
    "hyphenated-words": "a word with a hyphen or an apostrophe is more than one o2i token; "
                        "the prefix join and the per-element rules of convert() read it whole",
    "acronyms": "convert() keeps a word in capitals that is no word (IPTU); respell casefolds every word",
    "open-verb-forms": "an -ar verb form is exported for the rows of the tables only; "
                       "convert() also reads a form it builds from a row at run time",
}

_SPLIT = re.compile(r"[-'’\s]")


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


def scope(lex: Lexicon) -> List[str]:
    """Every word the fragment answers for, sorted."""
    words = set(lex.ao_pt_old2new_plural) | set(_ar_forms(lex.ao_pt_old2new))
    words |= set(lex.base_iv_drop) | set(_ar_forms(lex.base_iv_drop))
    words |= set(lex.differential_dropped) | set(lex.hyphen_dropped_plural)
    probe = {"rewrite": REWRITE, "words": {}}
    words |= {w for w in lex.wordset if apply({"respell": probe}, w) != w}
    return sorted(words)


def build(lex: Lexicon = None) -> Tuple[dict, Dict[str, List[str]]]:
    """The fragment, and the words of the scope it leaves out, by step of :data:`UNSUPPORTED`."""
    lex = lex or get_lexicon()
    rows: Dict[str, str] = {}
    left_out: Dict[str, List[str]] = {name: [] for name in UNSUPPORTED}
    probe = {"respell": {"rewrite": REWRITE, "words": {}}}
    for word in scope(lex):
        value = unicodedata.normalize("NFC", convert(word, SOURCE, TARGET).casefold())
        if _SPLIT.search(word) or _SPLIT.search(value):
            name = "hyphen-lexical" if word in lex.hyphen_dropped_plural else "hyphenated-words"
            left_out[name].append(word)
        elif apply(probe, word) != value:
            rows[word] = value
    fragment = {
        "ir_version": 1,
        "langs": ["pt-PT"],
        "respell": {"words": rows, "rewrite": REWRITE},
        "unsupported": sorted(f"{name}: {reason}" for name, reason in UNSUPPORTED.items()),
    }
    return fragment, left_out


if __name__ == "__main__":
    json.dump(build()[0], sys.stdout, ensure_ascii=False, indent=1, sort_keys=True)
    sys.stdout.write("\n")
