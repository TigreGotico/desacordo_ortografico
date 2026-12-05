"""The PT<->BR nasal-vowel alternation and the regist-/registr- pair."""
from __future__ import annotations

import re

from .tokens import _VOWELS


# Stressed open e/o before an intervocalic nasal: PT writes acute, BR circumflex.
# Restricted to m/n FOLLOWED BY A VOWEL so oxytones in -em/-om (tambem, parabens)
# are left untouched.
_NASAL_FOLLOW = "[mn][%s]" % _VOWELS
_RE_OPEN_NASAL = re.compile("([éó])(?=%s)" % _NASAL_FOLLOW)
_RE_CLOSED_NASAL = re.compile("([êô])(?=%s)" % _NASAL_FOLLOW)
_CLOSED = {"é": "ê", "ó": "ô"}
_OPEN = {"ê": "é", "ô": "ó"}


def nasal_vowel_to_br(word: str) -> str:
    """é/ó -> ê/ô before m or n and a vowel (académico -> acadêmico)."""
    return _RE_OPEN_NASAL.sub(lambda m: _CLOSED[m.group(1)], word)


def nasal_vowel_to_pt(word: str) -> str:
    """ê/ô -> é/ó before m or n and a vowel (acadêmico -> académico)."""
    return _RE_CLOSED_NASAL.sub(lambda m: _OPEN[m.group(1)], word)


_RE_REGISTR = re.compile("^(regist)r(?=[%s])" % _VOWELS, re.IGNORECASE)
_RE_REGIST = re.compile("^(regist)(?=[%s])" % _VOWELS, re.IGNORECASE)
# English words that share the stem keep their spelling: register, registered, registration.
_REGIST_ENGLISH = re.compile("(?:er|ers|ered|ering|ation|ations|ant|ants|able|ar's)", re.IGNORECASE)


def regist_to_pt(word: str) -> str:
    """registr- -> regist- before a vowel (registrar -> registar, registração -> registação)."""
    m = _RE_REGISTR.match(word)
    if m is None or _REGIST_ENGLISH.fullmatch(word, m.end()):
        return word
    return m.group(1) + word[m.end():]


def regist_to_br(word: str) -> str:
    """regist- -> registr- before a vowel (registar -> registrar, registo -> registro)."""
    m = _RE_REGIST.match(word)
    if m is None or _REGIST_ENGLISH.fullmatch(word, m.end()):
        return word
    return m.group(1) + "r" + word[m.end():]
