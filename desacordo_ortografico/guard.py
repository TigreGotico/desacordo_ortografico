"""Sister-language guard.

Some languages and recognised varieties look like Portuguese at the orthographic level
but are *not* Portuguese — Mirandese (a separate Astur-Leonese language), Galician
(especially in its reintegrationist spelling), Barranquenho (a Portuguese-Spanish contact
variety), and English and Spanish text that holds words with the old c and p (actual,
director). Converting them as if they were Portuguese would mangle them, so the detector
calls this guard first and, on a hit, reports a :class:`NotPortuguese` flag instead of an
orthography. The converter reads each sentence with the English and Spanish word lists
only, and leaves a flagged sentence and each code span as written.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from typing import List, Optional, Tuple

from .lexicon import Lexicon, get_lexicon
from .rules import _WORD_RE, words as _words


@dataclass
class NotPortuguese:
    """Signals that the text is a recognised non-(standard-)Portuguese variety."""

    lang: str                       # marker key, e.g. "mwl", "gl", "oki-barranquenho"
    name: str                       # human name, e.g. "Mirandese"
    confidence: float
    markers: List[str] = field(default_factory=list)
    convertible: bool = False
    status: str = ""

    @property
    def is_portuguese(self) -> bool:
        return False

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"NotPortuguese(lang={self.lang!r}, name={self.name!r}, confidence={self.confidence:.2f})"


def _marked(words: List[str]) -> set:
    """The words a token marker reads: words in lowercase and the first word."""
    return {w.lower() for i, w in enumerate(words) if i == 0 or w[0].islower()}


def _match(marker: dict, text_low: str, tokens: set, marked: set) -> bool:
    mtype = marker.get("type", "word")
    pat = marker["pattern"]
    if mtype == "word":
        return pat.lower() in tokens
    if mtype == "token":
        return any(re.search(pat, w) for w in marked)
    if mtype in ("substr", "char"):
        return pat.lower() in text_low
    if mtype == "regex":
        return re.search(pat, text_low) is not None
    return False  # pragma: no cover - unknown type


def detect_sister(text: str, lexicon: Optional[Lexicon] = None) -> Optional[NotPortuguese]:
    """Return a :class:`NotPortuguese` flag if ``text`` is a recognised sister variety.

    The best-scoring language that clears its threshold wins; ``None`` means the text is
    (or is most consistent with) Portuguese.
    """
    lex = lexicon or get_lexicon()
    text = unicodedata.normalize("NFC", text)
    text_low = text.lower()
    words = _words(text)
    tokens = {w.lower() for w in words}
    marked = _marked(words)
    portuguese = len(tokens & lex.portuguese_function_words)

    best: Optional[NotPortuguese] = None
    for key, spec in lex.sister_markers.items():
        hits = sorted(tokens & spec["words"])
        score = len(hits) - portuguese if spec.get("portuguese_counter") else len(hits)
        for marker in spec.get("markers", ()):
            if _match(marker, text_low, tokens, marked):
                score += marker.get("weight", 1)
                hits.append(marker.get("note") or marker["pattern"])
        threshold = spec.get("threshold", 3)
        if score >= threshold:
            # confidence grows past the threshold, capped at 0.99
            conf = min(0.99, 0.5 + 0.1 * (score - threshold) + 0.2)
            if best is None or conf > best.confidence:
                best = NotPortuguese(
                    lang=key,
                    name=spec.get("name", key),
                    confidence=round(conf, 2),
                    markers=hits,
                    convertible=spec.get("convertible", False),
                    status=spec.get("status", ""),
                )
    return best


_SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")
# ".", "!" or "?" with no space, after two letters and before a capital letter
_GLUED_END = re.compile(r"(?<=[^\W\d_]{2}[.!?])(?=[A-ZÀ-ÖØ-Þ])")
# a backtick span, or a token that holds "://" or "_", starts with "www.", is a path
# (starts with "/", "./" or "~/", or holds two slashes), or holds name.ext or a.b()
_CODE = re.compile(r"`[^`]*`|(?<!\S)(?:\S*://|www\.|[~.]?/|\S*_|\S*/\S*/"
                   r"|\S*[^\W\d_]\.(?:[A-Za-z]{1,4}(?!\w)|\w+\())\S*")


@lru_cache(maxsize=None)
def _counted(lex: Lexicon):
    """The (words, threshold, marker regex) of each language with ``portuguese_counter``,
    the union of their words and one regex of all their token markers."""
    counted = [(spec["words"], spec["threshold"],
                re.compile("|".join(m["pattern"] for m in spec["markers"])))
               for spec in lex.sister_markers.values() if spec.get("portuguese_counter")]
    evidence = frozenset().union(*(words for words, _, _ in counted))
    return counted, evidence, re.compile("|".join(rx.pattern for _, _, rx in counted))


def portuguese_spans(text: str, lexicon: Optional[Lexicon] = None) -> List[Tuple[str, bool]]:
    """Split ``text`` into ``(chunk, convert)`` pairs that join back to ``text``.

    ``convert`` is false for a code span, for a foreign run inside a sentence, and for a
    sentence that the English or the Spanish word list and token markers flag (the
    languages with ``portuguese_counter``). The markers of the other languages, which can
    fire on one name (Núñez), do not count here.

    A foreign run is 3 or more tokens with 2 or more evidence tokens (a function word or
    a token marker of these languages), one other token at most between two of them, and
    the capitalised tokens next to them, that starts with a capital letter after the first
    token (The Lord of the Rings). When the tokens outside
    the runs hold no foreign evidence, only the runs stay as written; else the sentence
    decides as a whole. A full stop with no space before a capital letter ends a sentence
    only when a part it makes is flagged, so Sr.Silva and ficheiro.Txt stay whole.
    Adjacent convertible chunks are joined, so a Portuguese text with no code span gives
    one pair.
    """
    lex = lexicon or get_lexicon()
    counted, evidence, marker = _counted(lex)

    def foreign(sentence: str) -> bool:
        words = _words(sentence)
        tokens = {w.lower() for w in words}
        portuguese = len(tokens & lex.portuguese_function_words)
        for own, threshold, rx in counted:
            score = len(tokens & own) - portuguese
            # the token markers of a language add at most 1
            if score >= threshold or score == threshold - 1 and any(map(rx.search, _marked(words))):
                return True
        return False

    def runs(sentence: str) -> List[Tuple[int, int]]:
        """Character ranges of the foreign runs; none when the rest holds foreign evidence."""
        tokens = list(_WORD_RE.finditer(sentence))
        low = [t.group().lower() for t in tokens]
        hits = [i for i, w in enumerate(low) if w in evidence
                or (i == 0 or w[0] == tokens[i].group()[0]) and marker.search(w)]
        if len(hits) < 2:
            return []
        groups: List[List[int]] = []
        for i in hits:
            gap = i - groups[-1][1] if groups else 0
            if gap == 1 or gap == 2 and low[i - 1] not in lex.portuguese_function_words:
                groups[-1][1:] = [i, groups[-1][2] + 1]
            else:
                groups.append([i, i, 1])
        found = []
        for first, last, count in groups:
            while first > 1 and tokens[first - 1].group()[0].isupper():
                first -= 1
            while last + 1 < len(tokens) and tokens[last + 1].group()[0].isupper():
                last += 1
            if last - first >= 2 and count >= 2 and first > 0 and tokens[first].group()[0].isupper():
                found.append((first, last))
        inside = {i for first, last in found for i in range(first, last + 1)}
        rest = sum(i not in inside for i in hits) - sum(
            w in lex.portuguese_function_words for i, w in enumerate(low) if i not in inside)
        if rest > 0:
            return []
        return [(tokens[first].start(), tokens[last].end()) for first, last in found]

    spans: List[Tuple[str, bool]] = []
    last = 0
    for end in [*_SENTENCE_END.finditer(text), None]:
        stop = len(text) if end is None else end.start()
        sentence = text[last:stop]
        parts = _GLUED_END.split(sentence)
        flags = [foreign(part) for part in parts]
        if len(parts) > 1 and not any(flags):
            parts, flags = [sentence], [foreign(sentence)]
        for sentence, flagged in zip(parts, flags):
            keep = runs(sentence)
            if flagged and not keep:
                spans.append((sentence, False))
                continue
            pos = 0
            for start, stop in sorted(keep + [c.span() for c in _CODE.finditer(sentence)]):
                if stop > pos:
                    spans += [(sentence[pos:max(pos, start)], True), (sentence[max(pos, start):stop], False)]
                    pos = stop
            spans.append((sentence[pos:], True))
        if end is not None:
            spans.append((end.group(0), True))
            last = end.end()
    merged: List[Tuple[str, bool]] = []
    for chunk, convert in spans:
        if merged and convert and merged[-1][1]:
            merged[-1] = (merged[-1][0] + chunk, True)
        elif chunk:
            merged.append((chunk, convert))
    return merged or [(text, True)]
