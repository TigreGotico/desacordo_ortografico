"""Vocabulary conversion between pt-BR and pt-PT, from the tugalex pair list."""
import bisect
import re
from functools import lru_cache

import tugalex
from tugalex.version import VERSION_STR

from .rules.tokens import _ABBREVIATIONS, _SENTENCE_END, _WORD_RE

LECTS = ("pt-BR", "pt-PT")
# a hashtag, handle, e-mail address or file name
_NOT_PROSE = re.compile(r"[@#]|\.\w")
_DOT_LETTER = re.compile(r"\.[^\W\d_]")
# a root, a home or relative path, or a Windows drive
_ROOTED = re.compile(r"(?:[/~]|\.{1,2}/|[A-Za-z]:[/\\])")
# a template slot: {name}, {{name}}, <name>, %(name)s, %s, %d, $name, ${name}
_SLOT = re.compile(r"\{\{[^{}\n]*\}\}|\{[^{}\n]*\}|<[^<>\s]+>|%\(\w+\)s|%[sd]|\$\{\w+\}|\$\w+")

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
# quantifiers and ordinal or adjective words that agree with the noun before it
_AGREEING = {
    "toda": "todo", "todas": "todos", "ambas": "ambos", "nenhuma": "nenhum", "alguma": "algum",
    "algumas": "alguns", "muitas": "muitos", "várias": "vários", "duas": "dois",
    "mesma": "mesmo", "mesmas": "mesmos", "outra": "outro", "outras": "outros",
    "própria": "próprio", "próprias": "próprios", "primeira": "primeiro",
    "primeiras": "primeiros", "segunda": "segundo", "segundas": "segundos",
    "última": "último", "últimas": "últimos", "nova": "novo", "novas": "novos",
    "única": "único", "únicas": "únicos",
}
_TO_MASCULINE = _DETERMINERS | _POSSESSIVES | _AGREEING
_TO_FEMININE = {m: f for f, m in _TO_MASCULINE.items()}
_CHANGING = {*_TO_MASCULINE, *_TO_MASCULINE.values()}
_TOKEN = re.compile(r"\S+")
# adjectives that follow a noun, as masculine singular forms; only these agree with a swapped noun.
# A word with a form that is also a finite verb form (limpo, leva) is not listed.
_ADJECTIVES_O = frozenset("""
    novo velho antigo moderno quebrado danificado aberto fechado ligado desligado pronto
    pequeno bonito feio caro rápido claro escuro branco preto cheio comprido grosso
    pesado cansado ocupado
    """.split())
# adjectives with a masculine form in -or or -ês, which add -a or -esa in the feminine
_ADJECTIVES_OR = frozenset({"trabalhador", "encantador", "vencedor", "criador"})
_ADJECTIVES_ES = frozenset({"inglês", "francês", "português", "japonês", "chinês", "holandês"})


def _agreement_forms() -> tuple[dict[str, str], dict[str, str]]:
    """Maps from masculine to feminine adjective forms, singular and plural, and its inverse."""
    to_feminine = {}
    for stem in _ADJECTIVES_O:
        to_feminine[stem] = stem[:-1] + "a"
        to_feminine[stem + "s"] = stem[:-1] + "as"
    for word in _ADJECTIVES_OR:
        to_feminine[word] = word + "a"
        to_feminine[word + "es"] = word + "as"
    for word in _ADJECTIVES_ES:
        to_feminine[word] = word[:-2] + "esa"
        to_feminine[word[:-2] + "eses"] = word[:-2] + "esas"
    return to_feminine, {f: m for m, f in to_feminine.items()}


_ADJ_TO_FEMININE, _ADJ_TO_MASCULINE = _agreement_forms()
# the word after a noun, on the same line
_NEXT_WORD = re.compile(r"[ \t]+([^\W\d_]+)(?![\w-])")
_GENDER_WORDS = {"m": "masculino", "f": "feminino"}
# the agreement chain, read from the noun leftwards: post-determiners, one core determiner,
# then a pre-determiner before a definite article or a partitive before "dos" or "das"
_CORE = {*_DETERMINERS, *_DETERMINERS.values()}
_DEFINITE = {"o", "a", "os", "as"}
_DEMONSTRATIVE = ("est", "ess", "aquel")
_PRE_DETERMINERS = {"todo", "toda", "todos", "todas", "ambos", "ambas"}
_PARTITIVES = {"um", "uma", "num", "numa", "dum", "duma", "nenhum", "nenhuma", "algum", "alguma",
               "alguns", "algumas", "muitos", "muitas", "vários", "várias", "dois", "duas"}
# cardinals with one form for both genders; they keep their form and do not end the chain
_NUMERALS = {"três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze",
             "vinte", "trinta", "cem", "mil"}
# adjectives with one form for both genders that stand before a noun; skipped like numerals
_NEUTRAL_ADJECTIVES = {"melhor", "melhores", "pior", "piores", "maior", "maiores", "menor", "menores",
                       "grande", "grandes", "jovem", "jovens", "principal", "principais",
                       "excelente", "excelentes", "atual", "atuais", "actual", "actuais"}
# a digit group such as 3, 1.000 or 10.000.000
_DIGITS = re.compile(r"\d+(?:\.\d{3})*")
# a count that takes the singular: "um ônibus", "1 ônibus"
_SINGULAR_COUNTS = {"um", "uma", "1"}
_POST_DETERMINERS = {
    *_POSSESSIVES, *_POSSESSIVES.values(),
    "outro", "outra", "outros", "outras", "mesmo", "mesma", "mesmos", "mesmas",
    "próprio", "própria", "próprios", "próprias", "primeiro", "primeira", "primeiros",
    "primeiras", "segundo", "segunda", "segundos", "segundas", "último", "última",
    "últimos", "últimas", "novo", "nova", "novos", "novas", "único", "única", "únicos",
    "únicas", "dois", "duas",
}


def vocabulary_revision() -> str:
    """Version of the tugalex pair list that `convert_vocabulary` reads."""
    return VERSION_STR


def _invariable_word(word: str) -> bool:
    """Whether a single word ending in -s has a plural equal to its singular, as "ônibus"."""
    return word.endswith("s") and "-" not in word and " " not in word


def _plural_l(head: str) -> str | None:
    """Plural of a head in -l: -ais, -éis or -eis, -óis or -uis. A head in -il has no rule."""
    if head.endswith("al"):
        return head[:-1] + "is"
    if head.endswith("el"):
        accented = any(c in "áâéêíóôõúã" for c in head)
        return head[:-2] + ("eis" if accented else "éis")
    if head.endswith("ol"):
        return head[:-2] + "óis"
    if head.endswith("ul"):
        return head[:-2] + "uis"
    return None


def _plural(phrase: str) -> str | None:
    """Plural of a noun or noun phrase, or None when no regular rule applies.

    The head is the first word. A head that ends in a vowel takes -s, a head in -r or -z
    takes -es, and a head in -m takes -ns. A head in -l takes the plural of `_plural_l`.
    A nasal -ão/-ãe/-õe ending, a head in -il, another consonant ending and a hyphenated
    compound have other plural rules, so they return None.
    """
    head, _, rest = phrase.partition(" ")
    if "-" in phrase or head.endswith(("ão", "ãe", "õe")):
        return None
    if head.endswith(tuple("aeiouáéíóúâêôãõ")):
        plural = head + "s"
    elif head.endswith(("r", "z")):
        plural = head + "es"
    elif head.endswith("m"):
        plural = head[:-1] + "ns"
    elif head.endswith("l"):
        plural = _plural_l(head)
        if plural is None:
            return None
    else:
        return None
    return plural + (" " + rest if rest else "")


def _friend_plurals(phrase: str) -> list[str]:
    """Plural forms of a false friend: -ões, -ães or -ãos for a head in -ão, else the regular plural.

    The head is the first word. A head in -ão takes -ões (rojão, rojões), -ães or -ãos.
    """
    head, _, rest = phrase.partition(" ")
    tail = " " + rest if rest else ""
    if head.endswith("ão"):
        return [head[:-2] + ending + tail for ending in ("ões", "ães", "ãos")]
    plural = _plural(phrase)
    return [plural] if plural else []


def _is_numeral(word: str) -> bool:
    return word in _NUMERALS or _DIGITS.fullmatch(word) is not None


def _chain_start(words: list[str], source_fem: bool) -> int:
    """Index of the first word of the agreement chain among the words before a noun.

    A coordinated pair ("um ou outro", "nem uma nem outra") is the whole chain. A pair
    ending in a numeral ("duas ou três") takes the core determiner before it. Otherwise
    the chain is the post-determiners, one core determiner, and one pre-determiner or partitive.
    Numerals and the adjectives of `_NEUTRAL_ADJECTIVES` are skipped, so they neither belong to the chain nor end it.
    """
    n = len(words)
    head = words
    while head and head[-1] in _NEUTRAL_ADJECTIVES:
        head = head[:-1]
    m = len(head)
    if m >= 4 and head[-4] == "nem" and head[-2] == "nem" and head[-3] in _CHANGING and head[-1] in _CHANGING:
        return m - 4
    if m >= 3 and head[-2] == "ou" and head[-3] in _CHANGING:
        if head[-1] in _CHANGING:
            return m - 3
        if _is_numeral(head[-1]):
            return m - 4 if m >= 4 and head[-4] in _CORE else m - 3
    positions = [k for k, word in enumerate(words) if not (_is_numeral(word) or word in _NEUTRAL_ADJECTIVES)]
    start = _kept_chain_start([words[k] for k in positions], source_fem)
    return positions[start] if start < len(positions) else n


def _kept_chain_start(words: list[str], source_fem: bool) -> int:
    """`_chain_start` for words without numerals."""
    n = len(words)
    i = n
    while i and words[i - 1] in _POST_DETERMINERS:
        i -= 1
    if i and words[i - 1] in _CORE:
        core = words[i - 1]
        i -= 1
        if (core in _DEFINITE or core.startswith(_DEMONSTRATIVE)) and i and words[i - 1] in _PRE_DETERMINERS:
            pre = words[i - 1]
            if pre.endswith("s") == core.endswith("s") and pre.endswith(("a", "as")) == source_fem:
                i -= 1
        elif core.startswith("d") and core.endswith("s") and i and words[i - 1] in _PARTITIVES:
            i -= 1
    elif i and words[i - 1] in _PRE_DETERMINERS | _PARTITIVES and words[i - 1].endswith(("a", "as")) == source_fem:
        i -= 1
    return i


def _plural_context(pre: str) -> bool:
    """Whether the noun's own chain makes it plural.

    Read from the noun leftwards: a plural word or a numeral other than one makes it plural,
    a singular determiner ends the chain. "ou" and "nem" join two counts.
    """
    for word in reversed(_TOKEN.findall(pre.lower())):
        if word in ("ou", "nem"):
            continue
        if _is_numeral(word):
            return word not in _SINGULAR_COUNTS
        return word.endswith("s")
    return False


def _agree(pre: str, change: str | None, noun: str) -> str:
    """`pre` with its agreement chain moved to the gender that `change` names.

    Words before the chain keep their form, as in "Mesmo o time perdeu." and "Ela própria a tela consertou."
    An adjective of `_NEUTRAL_ADJECTIVES` right before the noun whose number differs from its head is not
    an adjective of the noun, so the chain stays: "Deu à jovem telas novas."
    """
    if not change or not pre:
        return pre
    tokens = list(_TOKEN.finditer(pre))
    last = tokens[-1].group(0).lower()
    if last in _NEUTRAL_ADJECTIVES and last.endswith("s") != noun.split()[0].lower().endswith("s"):
        return pre
    start = _chain_start([t.group(0).lower() for t in tokens], change == "to_masculine")
    if start == len(tokens):
        return pre
    table = _TO_MASCULINE if change == "to_masculine" else _TO_FEMININE
    cut = tokens[start].start()

    def move(match: re.Match) -> str:
        word = match.group(0)
        return _keep_case(word, table[word.lower()]) if word.lower() in table else word

    return pre[:cut] + _TOKEN.sub(move, pre[cut:])


def _agree_adjective(text: str, end: int, change: str | None) -> tuple[int, int, str] | None:
    """The adjective right after the noun that ends at `end`, as (start, end, form) in the new gender.

    None when the gender stays, or when the next word is not a listed adjective.
    """
    if not change:
        return None
    match = _NEXT_WORD.match(text, end)
    if not match:
        return None
    word = match.group(1)
    form = (_ADJ_TO_MASCULINE if change == "to_masculine" else _ADJ_TO_FEMININE).get(word.lower())
    if form is None:
        return None
    return match.start(1), match.end(1), _keep_case(word, form)


def _head_genders(br: str, pt: str) -> tuple[str, str] | None:
    """(pt-BR gender, pt-PT gender) of the head word of each form, when they differ."""
    found = [_GENDER_WORDS.get(tugalex.TugaLexicon.get_noun_gender(form.split(" ", 1)[0]))
             for form in (br, pt)]
    return (found[0], found[1]) if None not in found and found[0] != found[1] else None


def _genders(pos: str) -> tuple[str, str] | None:
    """(pt-BR gender, pt-PT gender) when the pair field lists one per side and they differ.

    The field reads "br / pt", as in "nome feminino / masculino".
    """
    parts = pos.split("/")
    if len(parts) != 2:
        return None
    found = [next((g for g in ("feminino", "masculino") if g in part), None) for part in parts]
    return (found[0], found[1]) if found[0] and found[1] and found[0] != found[1] else None


def _common_target(pos: str, side: int) -> str | None:
    """Gender of the target word when the source word has both genders and the target has one.

    The field reads "br / pt", as in "nome masculino / nome de dois géneros". `side` is 0
    when pt-BR is the source.
    """
    parts = pos.split("/")
    if len(parts) != 2:
        return None
    found = ["mf" if "dois géneros" in part else next((g for g in ("feminino", "masculino") if g in part), None)
             for part in parts]
    return found[1 - side] if found[side] == "mf" and found[1 - side] in ("feminino", "masculino") else None


def _carries_other_gender(pre: str, target: str) -> bool:
    """Whether the agreement chain in `pre` has a word of the gender that `target` ("m" or "f") excludes."""
    words = [w.lower() for w in _TOKEN.findall(pre)]
    other = _TO_MASCULINE if target == "m" else _TO_FEMININE
    return any(w in other for w in words[_chain_start(words, target == "m"):])


@lru_cache(maxsize=2)
def _table(source: str) -> tuple[re.Pattern, dict[str, tuple[str, str | None, bool]], dict[str, str], dict[str, str]]:
    """Pattern of the source words, per word its target and the gender change, and the false friends.

    The gender change is "to_masculine", "to_feminine" or None. "keep_masculine" and
    "keep_feminine" mark a source word with both genders and a target with one: a chain
    of the other gender stays as written. The flag tells whether
    the pair has a plural, regular or listed; a pair without one is left alone after a plural determiner,
    unless its source word is invariable: the invariable map then gives the target plural.
    The false friends map each singular and regular plural to its singular.
    """
    friends = {word.lower() for word in tugalex.false_friends()}
    friend_base = {word: word for word in friends}
    for word in friends:
        for plural in _friend_plurals(word):
            friend_base[plural] = word
    forms: dict[str, tuple[str, str | None, bool]] = {}
    plurals: dict[str, tuple[str, str | None, bool]] = {}
    invariable: dict[str, str] = {}
    for pair in tugalex.variant_pairs():
        if pair.get("direction") == "br-to-pt" and source != "pt-BR":
            continue
        if source == "pt-BR":
            word, form, side = pair["br"], pair["pt"], 0
        else:
            word, form, side = pair["pt"], pair["br"], 1
        word = word.lower()
        if word in friends or word in forms:
            continue
        genders = _genders(pair["pos"]) or _head_genders(pair["br"], pair["pt"])
        change = None
        if genders:
            change = "to_masculine" if genders[1 - side] == "masculino" else "to_feminine"
        elif target_gender := _common_target(pair["pos"], side):
            change = "keep_masculine" if target_gender == "masculino" else "keep_feminine"
        if "plural" in pair:
            own, other = ("br", "pt") if side == 0 else ("pt", "br")
            plural, plural_form = pair["plural"][own].lower(), pair["plural"][other].lower()
        else:
            plural, plural_form = _plural(word), _plural(form)
        forms[word] = (form, change, bool(plural and plural_form))
        if plural == word and plural_form:
            invariable[word] = plural_form
        elif plural and plural_form:
            plurals[plural] = (plural_form, change, True)
        elif plural and _invariable_word(form):
            plurals[plural] = (form, change, True)
        if plural is None and plural_form and _invariable_word(word):
            invariable[word] = plural_form
    for plural, entry in plurals.items():
        forms.setdefault(plural, entry)
    phrases = sorted({*forms, *friend_base}, key=len, reverse=True)
    chain = "|".join([*sorted({*_CHANGING, *_NUMERALS, *_NEUTRAL_ADJECTIVES, "ou", "nem"}, key=len, reverse=True), r"\d+(?:\.\d{3})*"])
    pattern = re.compile(
        rf"(?P<pre>(?:(?<![\w-])(?:{chain})\s+)*)"
        rf"(?<![\w-])(?P<word>{'|'.join(re.escape(p) for p in phrases)})(?![\w-])",
        re.IGNORECASE,
    )
    return pattern, forms, friend_base, invariable


def _name_starts(text: str) -> set[int]:
    """Offsets of the capitalised words that are part of a name. A word in capitals is not a name.

    A word that opens a sentence is a name when a capitalised word follows it on the same line.
    """
    matches = list(_WORD_RE.finditer(text))
    out = set()
    for i, match in enumerate(matches):
        word = match.group(0)
        if not word[:1].isupper() or word.isupper():
            continue
        follower = matches[i + 1] if i + 1 < len(matches) else None
        follower_capital = follower is not None and follower.group(0)[:1].isupper()
        gap = text[matches[i - 1].end():match.start()] if i else None
        if gap is not None and matches[i - 1].group(0).lower() in _ABBREVIATIONS:
            gap = gap.removeprefix(".")
        if gap is None or _SENTENCE_END.search(gap):
            caps_follower = follower is not None and len(follower.group(0)) > 1 and follower.group(0).isupper()
            if follower_capital and not caps_follower and not text[match.end():follower.start()].strip(" \t"):
                out.add(match.start())
        # after a colon, a single capitalised word is a clause start; a run of capitals is a name
        elif not (":" in gap and not follower_capital):
            out.add(match.start())
    return out


def _is_address(token: str) -> bool:
    """Whether a whitespace-delimited token is a URL, an e-mail address, a file name, a hashtag or a handle.

    A token with a slash is an address only with a scheme, a leading ``www.``, an ``@``
    or a dotted part. Otherwise each side of the slash is prose.
    """
    if _ROOTED.match(token):
        return True
    if "/" not in token:
        return _NOT_PROSE.search(token) is not None
    return ("://" in token or token.startswith("www.") or "@" in token
            or any(_DOT_LETTER.search(part) for part in token.split("/")))


def _in_address(text: str, starts: list[int], ends: list[int], start: int, end: int) -> bool:
    """Whether the word at ``text[start:end]`` sits in an address token.

    `starts` and `ends` are the offsets of the whitespace-delimited tokens of `text`.
    A word right after a newline takes the token before the newline as its start,
    because the original end-of-string anchor matched before a final newline.
    """
    token_start = start
    left = start - 1
    if start and text[left] == "\n":
        token_start = left
        left -= 1
    k = bisect.bisect_right(starts, left) - 1
    if left >= 0 and k >= 0 and ends[k] > left:
        token_start = starts[k]
    token_end = end
    k = bisect.bisect_right(starts, end) - 1
    if k >= 0 and ends[k] > end:
        token_end = ends[k]
    return _is_address(text[token_start:token_end])


def _slot_spans(text: str) -> list[tuple[int, int]]:
    """Offsets of the template slots in `text`, as (start, end) pairs."""
    return [m.span() for m in _SLOT.finditer(text)]


def _in_slot(spans: list[tuple[int, int]], start: int, end: int) -> bool:
    """Whether ``text[start:end]`` overlaps one of the slot spans, which are sorted and disjoint."""
    j = bisect.bisect_left(spans, (end,))
    return j > 0 and spans[j - 1][1] > start


_MASK = " _ "


def _keep_case(found: str, form: str) -> str:
    if len(found) > 1 and found.isupper():
        return form.upper()
    if found[0].isupper():
        return form[0].upper() + form[1:]
    return form


def convert_vocabulary(text: str, source: str, target: str) -> str:
    """Replace words and phrases, singular and plural, of `source` by their `target` forms.

    Only vocabulary changes: spelling and grammar stay as written. A false friend
    takes the equivalent of its sense in the sentence; without one it stays as written.
    When the two forms differ in gender, the determiner right before the word follows;
    a listed adjective right after the word follows too; see `_agree_adjective`.
    """
    for lect in (source, target):
        if lect not in LECTS:
            raise ValueError(f"unknown lect {lect!r}: use one of {LECTS}")
    if source == target:
        return text
    pattern, forms, friend_base, invariable = _table(source)
    bounds = [0, *(m.end() for m in _SENTENCE_END.finditer(text)), len(text)]
    name_starts = _name_starts(text)
    slots = _slot_spans(text)
    tokens = [m.span() for m in re.finditer(r"\S+", text)]
    starts = [s for s, _ in tokens]
    ends = [e for _, e in tokens]

    def swap_friend(match: re.Match) -> str:
        key = match["word"].lower()
        base = friend_base[key]
        start = bisect.bisect_right(bounds, match.start()) - 1
        sentence = text[bounds[start]:bounds[start + 1]]
        context = [w for w in re.findall(r"\w+", sentence.lower()) if w not in (key, base)]
        form = tugalex.false_friend_equivalent(base, source, target, context)
        if form is None:
            return match.group(0)
        if key != base:
            form = tugalex.false_friend_equivalent_plural(base, source, target, context) or _plural(form)
            if form is None:
                return match.group(0)
        source_gender, target_gender = tugalex.false_friend_gender(base, source, target, context)
        if source_gender == "mf" and target_gender in ("m", "f") and _carries_other_gender(match["pre"], target_gender):
            return match.group(0)
        change = None
        if {source_gender, target_gender} == {"m", "f"}:
            change = "to_masculine" if target_gender == "m" else "to_feminine"
        adjective[:] = [_agree_adjective(text, match.end(), change)]
        return _agree(match["pre"], change, match["word"]) + _keep_case(match["word"], form)

    def swap(match: re.Match) -> str:
        start, end = match.span("word")
        is_name = any(start + m.start() in name_starts for m in _WORD_RE.finditer(match["word"]))
        if _in_slot(slots, start, end) or is_name or _in_address(text, starts, ends, start, end):
            return match.group(0)
        if match["word"].lower() in friend_base:
            return swap_friend(match)
        key = match["word"].lower()
        form, change, has_plural = forms[key]
        pre = match["pre"]
        if change in ("keep_masculine", "keep_feminine"):
            if _carries_other_gender(pre, "m" if change == "keep_masculine" else "f"):
                return match.group(0)
            change = None
        plural = _plural_context(pre)
        if plural and key in invariable:
            adjective[:] = [_agree_adjective(text, match.end(), change)]
            return _agree(pre, change, key) + _keep_case(match["word"], invariable[key])
        if not has_plural and plural:
            return match.group(0)
        adjective[:] = [_agree_adjective(text, match.end(), change)]
        return _agree(pre, change, key) + _keep_case(match["word"], form)

    adjective: list[tuple[int, int, str] | None] = []

    def gap(start: int, end: int, agreed: tuple[int, int, str] | None) -> str:
        """`text[start:end]`, with the adjective form of `agreed` when it lies inside."""
        if agreed is None or agreed[0] >= end:
            return text[start:end]
        return text[start:agreed[0]] + agreed[2] + text[agreed[1]:end]

    out, pos, agreed = [], 0, None
    for match in pattern.finditer(text):
        out.append(gap(pos, match.start(), agreed))
        adjective.clear()
        out.append(swap(match))
        agreed = adjective[0] if adjective else None
        pos = match.end()
    out.append(gap(pos, len(text), agreed))
    return "".join(out)
