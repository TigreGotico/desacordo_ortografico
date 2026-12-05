"""The case of the months, the seasons and Fulano, Sicrano, Beltrano."""
from __future__ import annotations

import re
from typing import List

from .tokens import _WORD_RE, words


_MONTHS = {
    "janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
    "agosto", "setembro", "outubro", "novembro", "dezembro",
}
# estio: the Portal Novo Acordo list (portal-novoacordo-pe-e.html) gives Estio -> estio
_SEASONS = {"primavera", "verão", "estio", "outono", "inverno"}
# The 1945 Acordo, Base XL, writes Fulano, Sicrano, Beltrano "e respectivos
# femininos" with a capital when they name a person, and in lowercase when they are a
# common noun: "esse fulano; aquela fulana; um fulano qualquer". AO1990 has no such
# rule; the Portal Novo Acordo list (portal-novoacordo-pe-f.html) gives Fulano -> fulano.
_PERSONS = {"fulano", "fulana", "sicrano", "sicrana", "beltrano", "beltrana"}
#: a word before Fulano that makes it a common noun (1945, Base XL)
_PERSON_DETERMINERS = frozenset({
    "o", "a", "os", "as", "um", "uma", "uns", "umas", "esse", "essa", "esses", "essas",
    "este", "esta", "estes", "estas", "aquele", "aquela", "aqueles", "aquelas",
})

#: a month after a capitalised word and one of these is part of a name: Rio de Janeiro,
#: O Primeiro de Janeiro (AO1990 Base XIX 2º b, f). Base XIX 1º b lowercases only the
#: month as a common noun.
_PARTICLES = frozenset({"de", "do", "da", "dos", "das"})

#: a period noun is a common noun, so the month after it is not part of a name:
#: Início de março, Meados de maio, Fim de janeiro, Metade de agosto (Base XIX 1º b). The
#: noun counts only at the start of a phrase or after a lowercase word: in Praça Final de
#: Maio it is part of a name (2º b, f).
_PERIOD_NOUNS = frozenset({"início", "fim", "fins", "final", "finais", "meados", "princípio",
                           "princípios", "começo", "começos", "metade", "metades"})

#: a capitalised article or preposition that opens a sentence is not part of a name:
#: No Início de Março
_FUNCTION_WORDS = frozenset({
    "o", "a", "os", "as", "um", "uma", "no", "na", "nos", "nas", "em", "de", "do", "da",
    "desde", "até", "por", "pelo", "pela", "para", "ao", "à", "aos", "às", "num", "numa",
})

#: opening quotes and brackets that may stand before the first word of a sentence
_OPENERS = "«“‘\"'(["

_CALENDAR_RE = re.compile(
    r"\b(%s)\b" % "|".join(sorted(_MONTHS | _SEASONS | _PERSONS, key=len, reverse=True)),
    re.IGNORECASE,
)


def _opens_period_noun(before: str, previous: List[str]) -> bool:
    """True when the last word of ``before`` is a period noun that starts a phrase or
    follows a lowercase word."""
    if previous[-2].lower() not in _PERIOD_NOUNS:
        return False
    tokens = list(_WORD_RE.finditer(before))
    if len(tokens) < 3:
        return True
    first = tokens[-3]
    gap = before[first.end(): tokens[-2].start()]
    if first.group()[:1].islower() or "\n" in gap or re.search(r"[.!?]", gap):
        return True
    opening = before[: first.start()].rstrip().rstrip(_OPENERS).rstrip()
    return first.group().lower() in _FUNCTION_WORDS and (not opening or opening[-1] in ".!?:—")


def recase_months(text: str, target: str) -> str:
    """Set the case of the months, the seasons and Fulano, Sicrano, Beltrano at the
    text level, where the position in the sentence is known.

    ``target`` is the norm family:

    - ``"ao1990"``: AO1990 Base XIX 1º b writes the months and the seasons in lowercase
      ("outubro; primavera"), and the Portal Novo Acordo lists give Fulano -> fulano.
    - ``"br"``: the Formulário of 1943, 49. 3.º Observação: "Os nomes dos meses devem
      escrever-se com inicial minúscula". A season is a common noun there too. Fulano
      stays as written.
    - ``"pt"``: the 1945 Acordo, Base XXXIX, writes "os nomes pertencentes ao
      calendário" with a capital (Abril, Outono, Primavera), and Base XL writes Fulano with
      a capital unless a determiner comes before it (esse fulano).
    - any other value (etymological, 1911): a month takes a capital, a season inside a
      sentence is lowercase.

    A word that opens a sentence keeps the case it is written in toward a lowercase
    target, and takes a capital toward the other ones. An opening quote or bracket does
    not stop a sentence opening: the Formulário of 1943, 49. 1.º, writes the capital "No
    começo do período, verso ou citação direta" («Janeiro chegou», disse ele). A text of
    one word is a headword, not a sentence, so it takes the case of the target. A word in
    capitals throughout keeps them.
    """
    lower = (_MONTHS | _SEASONS | _PERSONS if target == "ao1990"
             else _MONTHS | _SEASONS if target == "br"
             else set() if target == "pt" else _SEASONS)
    headword = len(words(text)) == 1

    def repl(m):
        word = m.group(0)
        if word.isupper():
            return word
        low = word.lower()
        if low in _PERSONS and target not in ("ao1990", "pt"):
            return word
        cap = low[:1].upper() + low[1:]
        before = text[: m.start()]
        prefix = before.rstrip().rstrip(_OPENERS).rstrip()
        if not headword and (not prefix or prefix[-1] in ".!?:—"):
            return word if target in ("ao1990", "br") else cap
        previous = words(before)
        if low in _MONTHS and len(previous) > 1 and previous[-1] in _PARTICLES and previous[-2][:1].isupper() \
                and not _opens_period_noun(before, previous):
            return word
        if low in lower:
            return low
        if low in _PERSONS and previous and previous[-1].lower() in _PERSON_DETERMINERS:
            return low
        return cap

    return _CALENDAR_RE.sub(repl, text)
