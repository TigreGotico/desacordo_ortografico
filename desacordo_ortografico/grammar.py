"""Grammar conversion between pt-BR and pt-PT.

Two rules: auxiliary *haver* to *ter* (``data/grammar_haver_ter.json``) and
*estar* + gerund to *estar a* + infinitive (``data/grammar_estar_gerund.json``).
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


def convert_grammar(text: str, source: str, target: str) -> str:
    """Convert two verb patterns from pt-BR to pt-PT.

    *Haver* before a past participle becomes *ter*. *Estar* + gerund becomes *estar a* + infinitive.
    The rules have one direction. Every other pair of lects returns the text unchanged.
    """
    for lect in (source, target):
        if lect not in LECTS:
            raise ValueError(f"unknown lect {lect!r}: use one of {LECTS}")
    if (source, target) != ("pt-BR", "pt-PT"):
        return text
    return _estar_gerund_to_a_infinitive(_haver_to_ter(text))
