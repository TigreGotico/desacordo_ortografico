"""Vocabulary conversion between pt-BR and pt-PT, from the tugalex pair list."""
import re
from functools import lru_cache

import tugalex
from tugalex.version import VERSION_STR

LECTS = ("pt-BR", "pt-PT")


def vocabulary_revision() -> str:
    """Version of the tugalex pair list that `convert_vocabulary` reads."""
    return VERSION_STR


@lru_cache(maxsize=2)
def _table(source: str) -> tuple[re.Pattern, dict[str, str]]:
    pairs = tugalex.br_to_pt_map() if source == "pt-BR" else tugalex.pt_to_br_map()
    avoid = {word.lower() for word in tugalex.false_friends()}
    forms = {word.lower(): targets[0] for word, targets in pairs.items() if word.lower() not in avoid}
    phrases = sorted(forms, key=len, reverse=True)
    pattern = re.compile(
        r"(?<![\w-])(" + "|".join(re.escape(p) for p in phrases) + r")(?![\w-])",
        re.IGNORECASE,
    )
    return pattern, forms


def _keep_case(found: str, form: str) -> str:
    if len(found) > 1 and found.isupper():
        return form.upper()
    if found[0].isupper():
        return form[0].upper() + form[1:]
    return form


def convert_vocabulary(text: str, source: str, target: str) -> str:
    """Replace words and phrases of `source` by their `target` forms.

    Only vocabulary changes: spelling and grammar stay as written. Words that
    tugalex lists as false friends are never changed.
    """
    for lect in (source, target):
        if lect not in LECTS:
            raise ValueError(f"unknown lect {lect!r}: use one of {LECTS}")
    if source == target:
        return text
    pattern, forms = _table(source)
    return pattern.sub(lambda m: _keep_case(m.group(0), forms[m.group(0).lower()]), text)
