"""Grammar conversion between pt-BR and pt-PT.

Three rules: auxiliary *haver* to *ter* (``data/grammar_haver_ter.json``),
*estar* + gerund to *estar a* + infinitive (``data/grammar_estar_gerund.json``) and
clitic placement (``data/grammar_clitic_placement.json``).
"""
import bisect
import json
import os
import re

from .vocabulary import LECTS, _MASK, _SLOT, _in_slot, _keep_case, _slot_spans

with open(os.path.join(os.path.dirname(__file__), "data", "grammar_haver_ter.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)

with open(os.path.join(os.path.dirname(__file__), "data", "grammar_estar_gerund.json"), encoding="utf-8") as _f:
    _ESTAR = json.load(_f)

# form -> (ter form, whether the form can be existential haver)
_FORMS = {form: (entry["ter"], entry["existential"]) for form, entry in _DATA["forms"].items()}
_SUBJECTS = frozenset(_DATA["subject_pronouns"])
_OBJECT_CLITICS = frozenset(_DATA["object_clitics"])
_ARTICLE_CUES = frozenset(_DATA["words_before_clitic_article"])
_CUE_ADVERBS = frozenset(_DATA["adverbs_before_haver"])
_PREPOSITIONS = frozenset(_DATA["prepositions_before_pronoun"])
_CLAUSE_BREAK = re.compile(r"[.,;:?!—()\"«»]")


def _alternation(words) -> str:
    return "|".join(re.escape(word) for word in sorted(words, key=len, reverse=True))


_PATTERN = re.compile(
    rf"(?<![\w-])(?P<aux>{_alternation(_FORMS)})(?:-(?P<clitic>{_alternation(_DATA['enclitics'])}))?(?![\w-])"
    rf"(?:\s+(?:{_alternation(_DATA['adverbs'])})(?![\w-]))?"
    rf"\s+(?P<part>\w*(?:ado|ido|ído)|{_alternation(_DATA['irregular_participles'])})(?![\w-])",
    re.IGNORECASE,
)


def _clause_words(masked: str, breaks: list[int], end: int) -> list[str]:
    """Words of the last 40 characters of the clause that ends at ``masked[:end]``.

    `breaks` are the clause-break offsets of `masked`, sorted.
    """
    k = bisect.bisect_left(breaks, end)
    clause_start = breaks[k - 1] + 1 if k else 0
    return re.findall(r"\w+", masked[max(clause_start, end - 40):end].lower())


def _subject_or_clitic_before(words: list[str]) -> bool:
    """Whether the words right before the auxiliary give it a subject or an object clitic."""
    if words and words[-1] in _CUE_ADVERBS:
        words.pop()
    if not words:
        return False
    last = words[-1]
    if last in _SUBJECTS:
        return len(words) < 2 or words[-2] not in _PREPOSITIONS
    if last in _OBJECT_CLITICS:
        return True
    if last in ("o", "a", "os", "as", "se") and len(words) >= 2:
        return words[-2] in _SUBJECTS or (last != "se" and words[-2] in _ARTICLE_CUES)
    return False


def _becomes_ter(match: re.Match, words: list[str]) -> bool:
    """Whether the match is a haver form that the data takes for the auxiliary *haver*.

    The existential forms are third person singular. They convert with a cue: the
    participle is *sido*, the auxiliary has an enclitic, or a subject or clitic comes before it.
    The other forms are never existential and always convert. `words` are the cue words before the auxiliary.
    """
    if match["clitic"] or not _FORMS[match["aux"].lower()][1]:
        return True
    return match["part"].lower() == "sido" or _subject_or_clitic_before(words)


def _haver_to_ter(text: str) -> str:
    """Replace the auxiliary *haver* before a past participle by *ter*.

    The auxiliary keeps its person and tense. The participle and the rest of the text stay as written.
    A template slot is never changed and never counts as a cue.
    """
    slots = _slot_spans(text)
    masked = _SLOT.sub(_MASK, text)
    breaks = [m.start() for m in _CLAUSE_BREAK.finditer(masked)]
    slot_ends = [end for _, end in slots]
    # offset in `masked` of each text position, as a running sum of the slot length changes
    shift = [0]
    for start, end in slots:
        shift.append(shift[-1] + len(_MASK) - (end - start))

    def swap(match: re.Match) -> str:
        if _in_slot(slots, match.start(), match.end()):
            return match.group(0)
        aux_start = match.start("aux")
        masked_end = aux_start + shift[bisect.bisect_right(slot_ends, aux_start)]
        if not _becomes_ter(match, _clause_words(masked, breaks, masked_end)):
            return match.group(0)
        aux = match["aux"]
        return _keep_case(aux, _FORMS[aux.lower()][0]) + match.string[match.end("aux"):match.end()]

    return _PATTERN.sub(swap, text)


_ESTAR_FORMS = frozenset(_ESTAR["estar_forms"]) | {_ESTAR["participle"]}
_PERFECT_AUXILIARIES = frozenset(_ESTAR["perfect_auxiliaries"])
_NOT_GERUNDS = frozenset(_ESTAR["not_gerunds"])
_IRREGULAR_GERUNDS = _ESTAR["irregular_gerunds"]
_COMPOUND_SUFFIX = _ESTAR["compound_suffix"]
_ENDINGS = {"ando": "ar", "endo": "er", "indo": "ir"}
_PROGRESSIVE = re.compile(
    rf"(?<![\w-])(?P<aux>{_alternation(_ESTAR_FORMS)})(?![\w-])"
    r"(?P<space>\s+)(?P<gerund>\w*(?:ando|endo|indo|ondo))(?![\w-])"
    r"(?P<chain>(?:\s+(?:e|ou)\s+\w*(?:ando|endo|indo|ondo)(?![\w-]))*)",
    re.IGNORECASE,
)
_COORDINATED = re.compile(r"(?P<space>\s+)(?P<conj>e|ou)(?P<space2>\s+)(?P<gerund>\w+)", re.IGNORECASE)


def _infinitive(gerund: str) -> str | None:
    """The infinitive of a gerund, or None when the word is not taken as a gerund."""
    if gerund[0].isupper() and not gerund.isupper():
        return None  # a proper name such as Fernando or Rolando
    word = gerund.lower()
    if word in _NOT_GERUNDS:
        return None
    if word in _IRREGULAR_GERUNDS:
        return _IRREGULAR_GERUNDS[word]
    for ending, replacement in _COMPOUND_SUFFIX.items():
        if word.endswith(ending):
            return word[: -len(ending)] + replacement
    ending = _ENDINGS.get(word[-4:])
    return word[:-4] + ending if ending else None


def _estar_gerund_to_a_infinitive(text: str) -> str:
    """Replace *estar* + gerund by *estar a* + infinitive.

    Only a gerund right after the form of *estar* converts. The participle *estado* converts
    only after a form of *ter* or *haver*, because *estado* is also a noun. A gerund in title
    case is a proper name and stays. Each *e* or *ou* + gerund that follows a converted gerund
    converts too, until the first word that is not a gerund.
    """
    slots = _slot_spans(text)

    def swap(match: re.Match) -> str:
        aux, gerund = match["aux"], match["gerund"]
        infinitive = _infinitive(gerund)
        if infinitive is None or _in_slot(slots, match.start(), match.end()):
            return match.group(0)
        if aux.lower() == _ESTAR["participle"]:
            before = re.search(r"(\w+)\s+$", text[: match.start()])
            if before is None or before[1].lower() not in _PERFECT_AUXILIARIES:
                return match.group(0)
        a = "A" if len(gerund) > 1 and gerund.isupper() else "a"
        space = match["space"]
        out = f"{aux}{space}{a}{space}{_keep_case(gerund, infinitive)}"
        chain, offset, done = match["chain"], match.start("chain"), 0
        for item in _COORDINATED.finditer(chain):
            word = item["gerund"]
            coordinated = _infinitive(word)
            if coordinated is None or _in_slot(slots, offset + item.start("gerund"), offset + item.end("gerund")):
                break
            a = "A" if len(word) > 1 and word.isupper() else "a"
            out += f"{item['space']}{item['conj']}{item['space2']}{a}{item['space2']}{_keep_case(word, coordinated)}"
            done = item.end()
        return out + chain[done:]

    return _PROGRESSIVE.sub(swap, text)


with open(os.path.join(os.path.dirname(__file__), "data", "grammar_clitic_placement.json"), encoding="utf-8") as _f:
    _CLITIC = json.load(_f)

_ATTRACTORS = frozenset(word for words in _CLITIC["attractors"].values() for word in words) - {"ou"}
_NOT_INFINITIVES = frozenset(_CLITIC["not_infinitives"])
_SE_INFINITIVES = frozenset(_CLITIC["se_infinitives"])
_SE_NEXT_WORDS = frozenset(_CLITIC["se_next_words"])
_NEXT_WORD = re.compile(r"\s*(\w+)?")
_AUX_FORMS = [form for forms in _CLITIC["auxiliaries"].values() for form in forms]
_INITIAL = _CLITIC["sentence_initial"]
_PAUSE = re.compile(r"[.,;:?!—–()\"«»…\n]|\s-\s")
_LOCUTION = re.compile(
    rf"(?<![\w-])(?P<aux>{_alternation(_AUX_FORMS)})(?P<space>\s+)"
    rf"(?P<clitic>{_alternation(_CLITIC['clitics'])})\s+(?P<inf>\w*(?:ar|er|ir|or|ôr))(?![\w-])",
    re.IGNORECASE,
)
_SENTENCE_START = re.compile(
    r"(?P<lead>\A[\s\"«“(—–-]*|(?<=[.!?…])[\"»”)]*\s[\s\"«“(—–-]*|(?<=\n)[ \t\"«“(—–-]*)"
    rf"(?P<clitic>{_alternation(_INITIAL['clitics'] + ['se'])})\s+(?P<verb>[^\W\d_]\w*)(?![\w-])"
    r"(?P<next>\s+\w+)?",
    re.IGNORECASE,
)


def _clause_words_between(text: str, pauses: list[int], start: int, end: int) -> tuple[list[str], list[str]]:
    """Lower case words of the clause that holds ``text[start:end]``, before and after it.

    A template slot is not a word.
    """
    k = bisect.bisect_left(pauses, start)
    clause_start = pauses[k - 1] + 1 if k else 0
    clause_end = pauses[k] if k < len(pauses) else len(text)

    def words(piece: str) -> list[str]:
        return re.findall(r"\w+", _SLOT.sub(_MASK, piece).lower())

    return words(text[clause_start:start]), words(text[end:clause_end])


def _attracts(before: list[str], after: list[str]) -> bool:
    """Whether a word that calls for a clitic before the verb stands in the clause.

    `before` and `after` are the clause words before the auxiliary and after the clitic.
    The correlative *ou ... ou* counts when the clause holds two *ou*.
    """
    return (before + after).count("ou") > 1 or any(word in _ATTRACTORS for word in before)


def _case_clitic(reference: str, clitic: str) -> str:
    return clitic.upper() if len(reference) > 1 and reference.isupper() else clitic.lower()


def _se_is_clitic(text: str, match: re.Match) -> bool:
    """Whether *se* in a locution match is the clitic and not the conjunction."""
    if match["inf"].lower() not in _SE_INFINITIVES:
        return False
    following = _NEXT_WORD.match(text, match.end())[1]
    return following is None or following.lower() in _SE_NEXT_WORDS


def _locution_enclisis(text: str) -> str:
    """Move a clitic from before the infinitive of a verbal locution to after it.

    ``deve se registrar`` gives ``deve registrar-se``. A word that calls for proclisis
    in the same clause before the auxiliary keeps the clitic where it is. The clitic *se*
    moves only before an infinitive on the list of pronominal verbs: after *vou se puder* the
    *se* is the conjunction and *puder* is a future subjunctive, and the two forms of regular
    verbs are the same. It also needs the end of the clause or a preposition, an adverb or
    a conjunction after the infinitive: a bare object (*vou se encontrar tempo*) means *se* is the conjunction.
    """
    slots = _slot_spans(text)
    pauses = [m.start() for m in _PAUSE.finditer(text) if not _in_slot(slots, m.start(), m.end())]

    def swap(match: re.Match) -> str:
        if _in_slot(slots, match.start(), match.end()) or match["inf"].lower() in _NOT_INFINITIVES:
            return match.group(0)
        if match["clitic"].lower() == "se" and not _se_is_clitic(text, match):
            return match.group(0)
        if _attracts(*_clause_words_between(text, pauses, match.start(), match.end())):
            return match.group(0)
        inf, clitic = match["inf"], _case_clitic(match["inf"], match["clitic"])
        return f"{match['aux']}{match['space']}{inf}-{clitic}"

    return _LOCUTION.sub(swap, text)


def _initial_enclisis(text: str) -> str:
    """Put a sentence-initial clitic after the finite verb that follows it.

    ``Me desculpe.`` gives ``Desculpe-me.`` A future or conditional verb stays, because
    its clitic goes inside the verb. ``Se`` moves only before *trata* or *tratam* and
    *de*, because ``se`` at the start of a sentence is mostly a conjunction.
    """
    slots = _slot_spans(text)
    endings = tuple(_INITIAL["future_conditional_endings"])

    def swap(match: re.Match) -> str:
        clitic, verb = match["clitic"], match["verb"]
        word = verb.lower()
        keep = match.group(0)
        if _in_slot(slots, match.start("clitic"), match.end("verb")) or word.endswith(endings):
            return keep
        if clitic.lower() == "se":
            following = (match["next"] or "").strip().lower()
            if word not in _INITIAL["se_verbs"] or following not in _INITIAL["se_verb_followed_by"]:
                return keep
        if not (verb[0].islower() or (len(clitic) > 1 and clitic.isupper())):
            return keep  # a title-case word after the clitic is a name, as in *Te Deum*
        moved = verb.upper() if len(clitic) > 1 and clitic.isupper() else verb[0].upper() + verb[1:]
        return f"{match['lead']}{moved}-{_case_clitic(clitic, clitic)}{match['next'] or ''}"

    return _SENTENCE_START.sub(swap, text)


def convert_grammar(text: str, source: str, target: str) -> str:
    """Convert three verb patterns from pt-BR to pt-PT.

    *Haver* before a past participle becomes *ter*. *Estar* + gerund becomes *estar a* + infinitive.
    A clitic before the infinitive of a verbal locution, or at the start of a sentence, moves after the verb.
    The rules have one direction. Every other pair of lects returns the text unchanged.
    """
    for lect in (source, target):
        if lect not in LECTS:
            raise ValueError(f"unknown lect {lect!r}: use one of {LECTS}")
    if (source, target) != ("pt-BR", "pt-PT"):
        return text
    return _initial_enclisis(_locution_enclisis(_estar_gerund_to_a_infinitive(_haver_to_ter(text))))
