"""Mirandese spelling conversion and norm labels.

The only conversion is Convencao 1999 to the Primeira Adenda.  It reads the
word rows in ``data/mwl.json``; a form without a row stays as written.  This is
deliberate: the Convencao uses the circumflex for several different purposes,
and removing it everywhere changes the pronunciation of some words.

The label ids are the ones agreed with textnorm.  Pre-Convencao text is
flag-only until each of its spelling patterns has a source.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

from .rules.tokens import apply_to_words, words

PRE_CONVENCAO = "mwl-pre-convencao"
CONVENCAO_1999 = "mwl-convencao-1999"
ADENDA = "mwl-adenda"

_DATA = json.loads(
    (Path(__file__).parent / "data" / "mwl.json").read_text(encoding="utf-8")
)
_ROWS = {row["form"]: row["value"] for row in _DATA["rows"]}
_VALUES = frozenset(_ROWS.values())
_SOURCES = tuple(_DATA["_sources"])

# Leite de Vasconcellos, Estudos de Philologia Mirandesa, vol. 1 (1900):
# these spellings occur in the pre-Convencao text.  They are evidence for
# the flag, not conversion rules.  nuôsso is NOT in this set: the Convencao
# writes it (possessive table, printed p. 33), so it labels Convencao 1999.
_PRE_CONVENCAO_FORMS = frozenset({
    "nôusso", "bôusso", "bitôsso", "fuòral", "suòlo", "fúran", "diêra",
})
_GRAVE_ACCENTS = frozenset("àèìòù")
# Ferreira, scrita.md line 409: after the Primeira Adenda no word carries a
# circumflex, so a rising-diphthong circumflex labels the Convencao spelling.
# Ambiguous words (mirandês, mirandés) carry no label: both norms write them.
_RISING_DIPHTHONGS = ("iê", "uô", "yê")
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?…])\s+|\n+")


def _convert_word(word: str) -> Optional[str]:
    """Return the Adenda form of a lowercase word, or None to keep it."""
    return _ROWS.get(word)


def convert_mwl(text: str, source: str, target: str) -> str:
    """Convert Mirandese text between two supported spelling norms.

    Only ``mwl-convencao-1999`` to ``mwl-adenda`` is supported.  The
    pre-Convencao norm is flag-only, and every other pair is rejected.
    """
    if source == PRE_CONVENCAO or target == PRE_CONVENCAO:
        raise ValueError("mwl-pre-convencao is flag-only; no conversion is supported")
    if source == CONVENCAO_1999 and target == ADENDA:
        return apply_to_words(text, _convert_word)
    raise ValueError(f"unsupported Mirandese conversion: {source} -> {target}")


def _is_pre_convencao(word: str) -> bool:
    return word in _PRE_CONVENCAO_FORMS or any(c in word for c in _GRAVE_ACCENTS)


def _is_convencao_1999(word: str) -> bool:
    return word in _ROWS or any(d in word for d in _RISING_DIPHTHONGS)


def _is_adenda(word: str) -> bool:
    return word in _VALUES


def detect_mwl(text: str) -> Optional[str]:
    """Return the norm label supported by the spelling evidence in ``text``.

    Pre-Convencao evidence wins over the other labels, and Convencao evidence
    wins over Adenda evidence when a sentence contains both.  No evidence
    returns None rather than guessing a norm.
    """
    tokens = [word.lower() for word in words(text)]
    if any(_is_pre_convencao(word) for word in tokens):
        return PRE_CONVENCAO
    if any(_is_convencao_1999(word) for word in tokens):
        return CONVENCAO_1999
    if any(_is_adenda(word) for word in tokens):
        return ADENDA
    return None


def label_mwl(text: str) -> list[tuple[str, Optional[str]]]:
    """Return ``(sentence, label)`` pairs for the sentences in ``text``."""
    return [
        (sentence, detect_mwl(sentence))
        for sentence in _SENTENCE_SPLIT.split(text.strip())
        if sentence
    ]
