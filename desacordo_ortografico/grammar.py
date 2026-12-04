"""Grammar conversion between pt-BR and pt-PT, from ``data/grammar_haver_ter.json``."""
import json
import os
import re

from .vocabulary import LECTS, _keep_case

with open(os.path.join(os.path.dirname(__file__), "data", "grammar_haver_ter.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)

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


def _subject_or_clitic_before(before: str) -> bool:
    """Whether the words right before the auxiliary give it a subject or an object clitic."""
    clause = _CLAUSE_BREAK.split(before)[-1]
    words = re.findall(r"\w+", clause[-40:].lower())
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


def _becomes_ter(match: re.Match, before: str) -> bool:
    """Whether the match is a haver form that the data takes for the auxiliary *haver*.

    The existential forms are third person singular. They convert with a cue: the
    participle is *sido*, the auxiliary has an enclitic, or a subject or clitic comes before it.
    The other forms are never existential and always convert.
    """
    if match["clitic"] or not _FORMS[match["aux"].lower()][1]:
        return True
    return match["part"].lower() == "sido" or _subject_or_clitic_before(before)


def _swap(match: re.Match) -> str:
    aux = match["aux"]
    if not _becomes_ter(match, match.string[:match.start("aux")]):
        return match.group(0)
    return _keep_case(aux, _FORMS[aux.lower()][0]) + match.string[match.end("aux"):match.end()]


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
