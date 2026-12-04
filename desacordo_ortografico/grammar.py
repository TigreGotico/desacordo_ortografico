"""Grammar conversion between pt-BR and pt-PT, from ``data/grammar_haver_ter.json``."""
import json
import os
import re

from .vocabulary import LECTS, _keep_case

with open(os.path.join(os.path.dirname(__file__), "data", "grammar_haver_ter.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)

_FORMS = _DATA["forms"]
_AUX = "|".join(re.escape(form) for form in sorted(_FORMS, key=len, reverse=True))
_ADVERBS = "|".join(re.escape(adverb) for adverb in _DATA["adverbs"])
_PARTICIPLE = "|".join(
    [r"\w+(?:ado|ido)", *(re.escape(word) for word in _DATA["irregular_participles"])])
# haver + at most one adverb + an invariable masculine singular participle
_PATTERN = re.compile(
    rf"(?<![\w-])(?P<aux>{_AUX})(?![\w-])"
    rf"(?:\s+(?:{_ADVERBS})(?![\w-]))?"
    rf"\s+(?:{_PARTICIPLE})(?![\w-])",
    re.IGNORECASE,
)


def _swap(match: re.Match) -> str:
    aux = match["aux"]
    return _keep_case(aux, _FORMS[aux.lower()]) + match.string[match.end("aux"):match.end()]


def convert_grammar(text: str, source: str, target: str) -> str:
    """Replace the auxiliary *haver* before a past participle by *ter*, for pt-BR to pt-PT.

    The rule has one direction. Every other pair of lects returns the text unchanged.
    The auxiliary keeps its person and tense. The participle and the rest of the text stay as written.
    """
    for lect in (source, target):
        if lect not in LECTS:
            raise ValueError(f"unknown lect {lect!r}: use one of {LECTS}")
    if (source, target) != ("pt-BR", "pt-PT"):
        return text
    return _PATTERN.sub(_swap, text)
