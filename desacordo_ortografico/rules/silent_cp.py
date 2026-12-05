"""AO1990 Base IV 1º: the silent c and p of the European norm.
"""
from __future__ import annotations

from typing import Collection, Mapping

from .tokens import lookup_with_ar_forms, lookup_with_plural


#: The sequences of Base IV 1º: "cc (segundo c com valor de sibilante), cç e ct" and
#: "pc (c com valor de sibilante), pç e pt", each with the c or the p dropped.
_CP_DROP = [("cc", "c"), ("cç", "ç"), ("ct", "t"), ("pc", "c"), ("pç", "ç"), ("pt", "t")]


def drop_silent_cp(word: str, table: Mapping[str, str], wordset: Collection[str] = frozenset()) -> str:
    """Drop a silent c/p from a Base IV 1º sequence (AO1990, European), for the regular
    plural of a word the AO1990 map ``table`` lists (actos -> atos) and the regular forms
    of an -ar verb that it lists (:func:`lookup_with_ar_forms`: adoptou -> adotou).

    Whether the consonant is silent is a fact about each word: Base IV 1º a keeps it
    where the cultivated pronunciation says it (apto, rapto) and 1º b drops it where it
    is mute (ato, ótimo). So the step drops only the consonant the map drops, and a word
    the map does not hold stays as written: dropping a pronounced consonant gives another
    word (apta -> ata, copta -> cota). One-way.
    """
    form = lookup_with_plural(word, table)
    if form is None:
        form = lookup_with_ar_forms(word, table, wordset)
    return form if form is not None and _drops_cp(word, form) else word


def restore_silent_cp(word: str, table: Mapping[str, str]) -> str:
    """The inverse of :func:`drop_silent_cp`, for the regular plural of a word the
    reverse AO1990 map ``table`` lists (atos -> actos) and the regular forms of an -ar
    verb that it lists (adotou -> adoptou). One-way."""
    form = lookup_with_plural(word, table)
    if form is None:
        form = lookup_with_ar_forms(word, table)
    return form if form is not None and _drops_cp(form, word) else word


def _drops_cp(old: str, new: str) -> bool:
    """True when ``new`` is ``old`` without the c or p of a Base IV 1º sequence."""
    return any(old.replace(pat, rep) == new for pat, rep in _CP_DROP)
