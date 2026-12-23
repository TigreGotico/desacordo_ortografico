"""Tokenising: the word pattern, the case of a word, and the lookups of a word in a table
with its regular plural and its -ar verb forms.
"""
from __future__ import annotations

import re
from typing import Callable, Collection, List, Mapping, Optional, Tuple

# a word: ASCII letters and digits and U+00C0-U+024F, joined by a hyphen or an apostrophe
_WORD_RE = re.compile(r"[0-9A-Za-zÀ-ɏ]+(?:[-'’][0-9A-Za-zÀ-ɏ]+)*")
_VOWELS = "aeiouáàâãéêíóôõúü"
# the joints of a compound word: hyphen and apostrophes
_SEGMENT_SEP = re.compile(r"[-'’]")
_SEGMENT_PARTS = re.compile(r"([-'’])")


def _is_symbol(word: str) -> bool:
    """True for a word with a capital inside a segment that is not in capitals throughout
    (pH, kW, McDonald): a symbol or a name, not a lowercase word."""
    return not word.isupper() and any(s[1:] != s[1:].lower() for s in _SEGMENT_SEP.split(word))


def apply_to_words(
    text: str,
    fn: Callable[[str], str],
    is_word: Optional[Callable[[str], bool]] = None,
) -> str:
    """Apply ``fn`` to each word in ``text``, preserving case and punctuation.

    ``fn`` receives a lowercase word and returns a lowercase word; the original
    capitalisation pattern (UPPER / Title / lower) is re-applied to the result, per
    hyphen or apostrophe segment (see :func:`_match_case`). A word with a capital
    inside a segment and not in capitals throughout (pH, kW, McDonald, TVs) is a symbol
    or a name, not a lowercase word, and none of the three patterns can restore it: it
    is returned as written. When ``is_word`` is given, a word in capitals throughout
    whose lowercase form is no word is an acronym or a symbol, and it stays as written
    (IPTU, PPD, the axis Y; AO1990 Base I 2º c) and Base XIX 2º h): "Em siglas, símbolos
    ou abreviaturas internacionais ou nacionalmente reguladas com maiúsculas").
    """
    return map_words(text, lambda _i, word: fn(word), is_word)[0]


def map_words(
    text: str,
    fn: Callable[[int, str], Optional[str]],
    is_word: Optional[Callable[[str], bool]] = None,
) -> Tuple[str, List[int]]:
    """Apply ``fn`` to each word in ``text`` as :func:`apply_to_words` does, and give
    ``fn`` the index of the word in :func:`words` before the word. A word for which
    ``fn`` returns ``None`` stays as written.

    Returns the new text and, for each word of it, the index of the word of ``text``
    that it comes from. One word can become more than one (acha-de-armas -> acha de
    armas), so the indexes of the words after it move.
    """
    out: List[str] = []
    sources: List[int] = []
    last = 0
    for i, match in enumerate(_WORD_RE.finditer(text)):
        word = new = match.group(0)
        acronym = is_word is not None and word.isupper() and not is_word(word.lower())
        if not _is_symbol(word) and not acronym:
            form = fn(i, word.lower())
            new = word if form is None else _match_case(word, form)
        out += [text[last:match.start()], new]
        sources += [i] if new == word else [i] * len(_WORD_RE.findall(new))
        last = match.end()
    out.append(text[last:])
    return "".join(out), sources


#: A sentence end: the word after it opens a sentence.
_SENTENCE_END = re.compile(r"[.!?…\n]")
#: Abbreviations before a name whose period ends no sentence (o Sr. Silva, a Av. Brasil).
_ABBREVIATIONS = frozenset({"sr", "sra", "srs", "sras", "dr", "dra", "drs", "dras", "av", "d", "s"})


def names(text: str) -> List[bool]:
    """Tell, for each word of :func:`words`, whether it is written as a name: a word
    inside a sentence that starts with a capital, or has a part that does, and is not in
    capitals throughout.

    A word opens a sentence when no word comes before it or a sentence end (. ! ? … or
    a line break) comes between it and the word before it. The period of Sr., Sra., Dr.,
    Dra., Av., D. (Dom, Dona) or S. (São) is no sentence end; a colon or an opening
    quote is none either. A text with no word in lowercase gives no case signal, so it
    has no names.
    """
    matches = list(_WORD_RE.finditer(text))
    if not any(m.group(0).islower() for m in matches):
        return [False] * len(matches)
    out = [False]
    for prev, match in zip(matches, matches[1:]):
        word = match.group(0)
        gap = text[prev.end():match.start()]
        if prev.group(0).lower() in _ABBREVIATIONS:
            gap = gap.removeprefix(".")
        out.append(not _SENTENCE_END.search(gap) and not word.isupper()
                   and any(s[:1].isupper() for s in _SEGMENT_SEP.split(word)))
    return out


def lookup_with_plural(word: str, table: Mapping[str, str]) -> Optional[str]:
    """``table[word]``, or the plural of the table form when ``word`` is the regular
    plural of a table word (aspetos from aspeto, receções from receção, diretores from
    diretor); else ``None``. A form in a vowel or an oral diphthong (-a, -e, -i, -o, -u, -eu,
    -ai, -ói) takes -s: museu -> museus, papai -> papais (Cunha & Cintra, Nova Gramática do
    Português Contemporâneo, 7.ª ed., Formação do plural)."""
    if word in table:
        return table[word]
    if word.endswith("ões") and word[:-3] + "ão" in table and table[word[:-3] + "ão"].endswith("ão"):
        return table[word[:-3] + "ão"][:-2] + "ões"
    if word.endswith("s") and word[:-1] in table and table[word[:-1]][-1:] in "aeiou":
        return table[word[:-1]] + "s"
    if word.endswith("es") and word[:-2] in table and table[word[:-2]].endswith(("or", "z")):
        return table[word[:-2]] + "es"
    return None


#: What follows the infinitive's -ar in the first-conjugation model verb, cantar. Cunha &
#: Cintra, *Nova Gramática do Português Contemporâneo*, 7.ª ed., Lexikon 2017, cap. 13
#: "Verbo": "todos os verbos regulares da 1.ª conjugação formam os seus tempos pelo modelo
#: de cantar" (p. 419). Present canto, cantas, canta, cantamos, cantais, cantam (p. 402);
#: preterite cantei, cantaste, cantou (p. 403), whose stem is canta- ("canta(ste)",
#: "canta(mos)", p. 406); imperfect -ava, -avas, -ava, -ávamos, -áveis, -avam and present
#: subjunctive -e, -es, -e, -emos, -eis, -em (p. 404); imperative canta, cantai and
#: pluperfect -ra, -ras, -ra, -ramos, -reis, -ram (p. 405); imperfect subjunctive -sse,
#: -sses, -sse, -ssemos, -sseis, -ssem, and future subjunctive -r, -res, -r, -rmos, -rdes,
#: -rem (p. 406); future cantarei, cantarás, cantará, cantaremos, cantareis, cantarão and
#: conditional cantaria, cantarias, cantaria, cantaríamos, cantaríeis, cantariam (p. 407);
#: personal infinitive (pp. 407-408); gerund canta-ndo and participle canta-do (p. 408). The
#: first person plural of the preterite in -ámos is the European form: Acordo Ortográfico de
#: 1945, Base 17, "Assinala-se com o acento agudo, nos verbos regulares da primeira
#: conjugação, a terminação da primeira pessoa do plural do pretérito perfeito do indicativo:
#: amámos, louvámos, etc., e não amamos, louvamos, etc."; AO1990 Base IX 4 keeps it optional.
#: The VOP prints "adotamos / adotámos" (lemma 47917) and "detetamos / detetámos" (145642).
_AR_ENDINGS = frozenset({
    "o", "as", "a", "amos", "ámos", "ais", "am",
    "ei", "aste", "ou", "astes", "aram",
    "ava", "avas", "ávamos", "áveis", "avam",
    "ara", "aras", "áramos", "áreis",
    "arei", "arás", "ará", "aremos", "areis", "arão",
    "aria", "arias", "aríamos", "aríeis", "ariam",
    "e", "es", "emos", "eis", "em",
    "asse", "asses", "ássemos", "ásseis", "assem",
    "ares", "armos", "ardes", "arem",
    "ai", "ando", "ado", "ada", "ados", "adas",
})
#: The stem of a first-conjugation verb before e and elsewhere: "os verbos da 1.ª
#: conjugação cujos radicais terminem em -c, -ç e -g mudam tais letras, respectivamente,
#: em -qu, -c e -gu sempre que se lhes segue um -e: ficar - fiquei, justiçar - justicei,
#: chegar - cheguei" (Cunha & Cintra, cap. 13, p. 428).
_STEM_BEFORE_E = (("qu", "c"), ("c", "ç"), ("gu", "g"))
#: Verbs whose forms are also a frequent noun, so the forms stay as written: colete and
#: coleto (Priberam, colete: "Peça de vestuário, sem mangas, que se veste geralmente por
#: cima da camisa", nome masculino) beside the verb coletar, and retrato (Priberam: "Imagem
#: de pessoa reproduzida pela pintura, pelo desenho ou pela fotografia", nome masculino)
#: beside retratar. The infinitive row still converts.
_NOUN_HOMOGRAPH_VERBS = frozenset({"coletar", "retratar"})


def lookup_with_ar_forms(word: str, table: Mapping[str, str],
                         wordset: Collection[str] = frozenset()) -> Optional[str]:
    """``table[word]``, or the regular form of an -ar verb that a table row lists, with
    the same ending on the old and the new form (adoptou from adoptar -> adotar, projectaram,
    decepciona); else ``None``. The endings are those of the model verb in :data:`_AR_ENDINGS`.

    The stem stays as the row writes it, so the change of the row carries over. A stem that
    ends in c, ç or g changes before e (:data:`_STEM_BEFORE_E`) only if both forms of the row
    end in the same letter. A word of ``wordset``, the modern word list, stays as written:
    it is a word of its own (colecta, the noun), so no row decides it. A row whose new form
    is a locution (pedra-de-afiar -> pedra de afiar) gives no verb form, and neither does a
    verb of :data:`_NOUN_HOMOGRAPH_VERBS`.
    """
    if word in table:
        return table[word]
    if word in wordset:
        return None
    for ending in _AR_ENDINGS:
        if not word.endswith(ending):
            continue
        stem = word[:-len(ending)]
        spellings = [("", "")]
        if ending[0] == "e":
            spellings += [pair for pair in _STEM_BEFORE_E if stem.endswith(pair[0])]
        for before_e, base in spellings:
            lemma = stem[:len(stem) - len(before_e)] + base + "ar"
            new = table.get(lemma)
            if new is None or lemma in _NOUN_HOMOGRAPH_VERBS or not new.endswith("ar") or " " in new:
                continue
            new_stem = new[:-2]
            if before_e:
                if not new_stem.endswith(base):
                    continue
                new_stem = new_stem[:len(new_stem) - len(base)] + before_e
            return new_stem + ending
    return None


def words(text: str) -> List[str]:
    """Return the list of word tokens in ``text`` (original case)."""
    return _WORD_RE.findall(text)


def _match_case(original: str, transformed: str) -> str:
    """Re-apply the case of ``original`` to ``transformed``.

    A compound with a capital after a hyphen or an apostrophe (Trás-os-Montes, d'Arga)
    takes the case of each segment. When the segments join (Anti-Semitismo ->
    antissemitismo), the result takes the case of the first segment.
    """
    if original.isupper() and len(original) > 1:
        return transformed.upper()
    segments = _SEGMENT_SEP.split(original)
    if any(s[:1].isupper() for s in segments[1:]):
        parts = _SEGMENT_PARTS.split(transformed)
        if len(parts[::2]) != len(segments):
            return _match_case(segments[0], transformed)
        parts[::2] = [_match_case(s, p) for s, p in zip(segments, parts[::2])]
        return "".join(parts)
    if original[:1].isupper():
        return transformed[:1].upper() + transformed[1:]
    return transformed


def per_segment(word: str, fn: Callable[[str], str]) -> str:
    """Apply ``fn`` to each part of a hyphenated or elided word (além-rio, sobr'ôlho)."""
    parts = _SEGMENT_PARTS.split(word)
    parts[::2] = [fn(p) for p in parts[::2]]
    return "".join(parts)


#: The end of a verb form before lo, la, los or las, and the end of the full form. AO1990
#: Base VIII 1.º b): the form loses its final -r, -s or -z, "adorá-lo(s) [de
#: adorar-lo(s)]". Base XVII 1.º writes the same form in the tmesis (amá-lo-ei).
_BEFORE_LO = (("á", "ar"), ("i", "ir"), ("mo", "mos"))


def map_elements(word: str, fn: Callable[[str], str]) -> str:
    """Apply ``fn`` to each element of a hyphenated word. An element that ``fn`` leaves as
    written, before the pronoun lo, la, los or las, takes the change of its full verb form:
    adoptá-lo -> adotá-lo, as adoptar -> adotar."""
    parts = word.split("-")
    out = [fn(p) for p in parts]
    for i, pronoun in enumerate(parts[1:]):
        if pronoun not in ("lo", "la", "los", "las") or out[i] != parts[i]:
            continue
        for cut, full in _BEFORE_LO:
            if parts[i].endswith(cut):
                form = fn(parts[i].removesuffix(cut) + full)
                if form.endswith(full):
                    out[i] = form.removesuffix(full) + cut
    return "-".join(out)
