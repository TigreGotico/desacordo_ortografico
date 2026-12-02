"""Vocabulary conversion between pt-BR and pt-PT, from the tugalex pair list."""
import re
from functools import lru_cache

import tugalex
from tugalex.version import VERSION_STR

LECTS = ("pt-BR", "pt-PT")

# feminine -> masculine; the reverse direction inverts the table
_DETERMINERS = {
    "a": "o", "as": "os", "uma": "um", "umas": "uns",
    "da": "do", "das": "dos", "na": "no", "nas": "nos",
    "numa": "num", "numas": "nuns", "duma": "dum", "dumas": "duns",
    "pela": "pelo", "pelas": "pelos", "à": "ao", "às": "aos",
    "essa": "esse", "essas": "esses", "dessa": "desse", "dessas": "desses",
    "nessa": "nesse", "nessas": "nesses", "esta": "este", "estas": "estes",
    "desta": "deste", "destas": "destes", "nesta": "neste", "nestas": "nestes",
    "aquela": "aquele", "aquelas": "aqueles", "daquela": "daquele",
    "daquelas": "daqueles", "naquela": "naquele", "naquelas": "naqueles",
}
_POSSESSIVES = {
    "minha": "meu", "minhas": "meus", "tua": "teu", "tuas": "teus",
    "sua": "seu", "suas": "seus", "nossa": "nosso", "nossas": "nossos",
    "vossa": "vosso", "vossas": "vossos",
}
_TO_MASCULINE = _DETERMINERS | _POSSESSIVES
_TO_FEMININE = {m: f for f, m in _TO_MASCULINE.items()}


def vocabulary_revision() -> str:
    """Version of the tugalex pair list that `convert_vocabulary` reads."""
    return VERSION_STR


def _genders(pos: str) -> tuple[str, str] | None:
    """(pt-BR gender, pt-PT gender) when the pair field lists one per side and they differ.

    The field reads "br / pt", as in "nome feminino / masculino".
    """
    parts = pos.split("/")
    if len(parts) != 2:
        return None
    found = [next((g for g in ("feminino", "masculino") if g in part), None) for part in parts]
    return (found[0], found[1]) if found[0] and found[1] and found[0] != found[1] else None


@lru_cache(maxsize=2)
def _table(source: str) -> tuple[re.Pattern, dict[str, tuple[str, str | None]]]:
    """Pattern of the source words and, per word, its target and the gender change.

    The gender change is "to_masculine", "to_feminine" or None.
    """
    avoid = {word.lower() for word in tugalex.false_friends()}
    forms: dict[str, tuple[str, str | None]] = {}
    for pair in tugalex.variant_pairs():
        if source == "pt-BR":
            word, form, side = pair["br"], pair["pt"], 0
        else:
            word, form, side = pair["pt"], pair["br"], 1
        word = word.lower()
        if word in avoid or word in forms:
            continue
        genders = _genders(pair["pos"])
        change = None
        if genders:
            change = "to_masculine" if genders[1 - side] == "masculino" else "to_feminine"
        forms[word] = (form, change)
    phrases = sorted(forms, key=len, reverse=True)
    def alternatives(*tables: dict) -> str:
        words = {w for table in tables for w in (*table, *table.values())}
        return "|".join(sorted(words, key=len, reverse=True))

    determiners = alternatives(_DETERMINERS)
    possessives = alternatives(_POSSESSIVES)
    pattern = re.compile(
        rf"(?P<pre>(?<![\w-])(?:(?:{determiners})\s+)?(?:(?:{possessives})\s+)?)?"
        rf"(?<![\w-])(?P<word>{'|'.join(re.escape(p) for p in phrases)})(?![\w-])",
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
    tugalex lists as false friends are never changed. When the two forms differ in
    gender, the determiner right before the word follows; adjectives do not.
    """
    for lect in (source, target):
        if lect not in LECTS:
            raise ValueError(f"unknown lect {lect!r}: use one of {LECTS}")
    if source == target:
        return text
    pattern, forms = _table(source)

    def swap(match: re.Match) -> str:
        form, change = forms[match["word"].lower()]
        out = _keep_case(match["word"], form)
        pre = match["pre"]
        if not change or not pre:
            return pre + out
        table = _TO_MASCULINE if change == "to_masculine" else _TO_FEMININE
        tokens = re.findall(r"\S+|\s+", pre)
        return "".join(_keep_case(t, table[t.lower()]) if t.lower() in table else t for t in tokens) + out

    return pattern.sub(swap, text)
