"""Convert text between Portuguese orthographic norms.

A conversion is a path through the norm graph (:mod:`desacordo_ortografico.eras`).
Each edge carries a *forward* (older->newer) and *backward* transform built from the
deterministic rules (:mod:`rules`) and the curated lexicons (:mod:`lexicon`). Where an
authoritative word map exists (the AO1990 edges) it is applied first and the rules act
only as a fallback for words the map does not cover.

Each edge is an ordered list of named feature steps (:data:`FEATURES`). A caller can
pass ``features=`` to run only some of them; by default every feature runs.

The 1911 edge reads the pre-1911 -> 1911 rows of the spelling table
(``data/spelling.json``, see :mod:`lexicon`). The forward pass reads every such row
(comsigo -> consigo, Formulário Ortográfico of 1911, Base XV). The backward pass reads
the curated rows only. The edges out of 1911, toward pt_1945 and br_1943, read the
reforma_1911 rows of the table (quási -> quase), then apply the rules of :mod:`rules`
that quote the Acordo Ortográfico of 1945 and the Formulário Ortográfico of 1943
(tambêm -> também).

Forward conversion (toward newer norms) is well defined. Backward conversion is, for
several edges, *lexical and lossy*: dropping a silent consonant or an accent throws
away information that no rule can recover. The :class:`ConversionResult` reports this
via ``lossless`` and ``warnings`` instead of silently guessing.
"""
from __future__ import annotations

import unicodedata
from itertools import islice
from dataclasses import dataclass, field
from typing import Callable, Collection, Dict, FrozenSet, List, Mapping, Optional, Sequence, Tuple

from .guard import portuguese_spans
from .eras import NORMS, Era, Norm, Variant, find_path
from .lexicon import AO_ROW_CLASSES, Lexicon, ao_row_class, get_lexicon
from .rules import (
    accent_guess, ao1990_accents, edges_1911, grave_1971, months, nasal, prefixes, silent_cp, tokens, trema)
from .rules.reform_1911 import is_foreign_spelling, reform_1911_digraphs, reform_1911_geminates

WordFn = Callable[[str], str]

#: Every feature an edge can apply. ``convert(..., features=...)`` takes a subset.
FEATURES: FrozenSet[str] = frozenset({
    # Reforma de 1911
    "1911-word-map", "1911-digraphs", "1911-geminates", "1911-accent-restore",
    # trema (PT 1945, BR 1971 on a hiatus, AO1990)
    "trema",
    # the edges out of 1911 (BR 1943, PT 1945): the word rows, the oxytones in -êm, the
    # grave on a u after q or g, the initial sc, and the PT 1945 differential circumflex
    "post-1911-word-map", "oxytone-em", "grave-u", "initial-sc", "differential-1945",
    # subtonic grave accents (PT 1973, BR 1971)
    "subtonic-grave",
    # BR 1943 and the AO1990 PT/BR divergence
    "base-iv", "ptbr-divergence", "nasal-vowel",
    # BR 1971 differential circumflex
    "differential-1971",
    # the tugalex AO1990 word maps, by row class
    *(f"ao-map-{cls}" for cls in AO_ROW_CLASSES),
    # AO1990 rules and curated lists
    "differential", "hyphen-lexical", "silent-cp", "diphthong-accent", "hiatus-accent",
    "gu-qu-accent",
    "prefix-rs",
    # the ABL VOLP decisions for pt-BR words
    "volp",
    # month casing (text level)
    "months",
})


@dataclass
class _Pass:
    """One direction of an edge.

    A word that ``table`` holds is owned by the table: it gets the table value when the
    feature ``table_feature(word)`` is enabled, and stays as written otherwise. Every
    other word runs through ``steps`` in order, each step only when its feature is
    enabled. With ``plurals`` the table also owns the regular plural of each word it
    holds. ``verbs`` gives the new form of a regular form of an -ar verb that the table
    holds, and ``verb_feature(word, form)`` the feature of that row. A word for which
    ``skip`` is true runs no step. A word that is ``decided`` as written gets no verb form
    from ``verbs``.
    """

    steps: List[Tuple[str, WordFn]] = field(default_factory=list)
    table: Optional[Mapping[str, str]] = None
    table_feature: Optional[Callable[[str], str]] = None
    plurals: bool = False
    verbs: Optional[Callable[[str], Optional[str]]] = None
    verb_feature: Optional[Callable[[str, str], str]] = None
    skip: Optional[Callable[[str], bool]] = None
    # the noun forms of a word that converts only after one of ``noun_before``
    noun_forms: Mapping[str, str] = field(default_factory=dict)
    noun_before: FrozenSet[str] = frozenset()

    def apply(self, word: str, enabled: FrozenSet[str], decided: bool = False, before: str = "") -> str:
        if self.noun_forms and before.lower() in self.noun_before and word.lower() in self.noun_forms:
            if self.table_feature(word) not in enabled:
                return word
            form = self.noun_forms[word.lower()]
            return form.capitalize() if word[0].isupper() else form
        if self.table is not None:
            form = (tokens.lookup_with_plural(word, self.table) if self.plurals
                    else self.table.get(word))
            if form is not None:
                return form if self.table_feature(word) in enabled else word
            if self.verbs is not None and not decided and (form := self.verbs(word)) is not None:
                return form if self.verb_feature(word, form) in enabled else word
        if self.skip is not None and self.skip(word):
            return word
        for feature, fn in self.steps:
            if feature in enabled:
                word = fn(word)
        return word


@dataclass
class _Edge:
    """Forward/backward passes for one graph edge."""

    forward: _Pass
    backward: _Pass
    reversible_forward: bool = True
    reversible_backward: bool = True
    note: str = ""


@dataclass
class ConversionResult:
    """The outcome of a conversion."""

    text: str
    source: str
    target: str
    lossless: bool = True
    warnings: List[str] = field(default_factory=list)
    alternatives: Dict[str, List[str]] = field(default_factory=dict)

    def __str__(self) -> str:  # pragma: no cover - trivial
        return self.text


class OrthographyConverter:
    """Stateful converter holding the shared :class:`Lexicon`."""

    def __init__(self, lexicon: Optional[Lexicon] = None) -> None:
        self.lex = lexicon or get_lexicon()
        self._edges = self._build_edges()
        self._valid_verbs: Dict[str, Dict[str, str]] = {}

    def convert(
        self,
        text: str,
        source: "str | Norm",
        target: "str | Norm",
        variant: Optional[str] = None,
        features: Optional[Collection[str]] = None,
        pos_tags: Optional[Sequence[Tuple[str, str]]] = None,
    ) -> ConversionResult:
        """Convert ``text`` from ``source`` to ``target``.

        ``features`` names the :data:`FEATURES` to apply. ``None`` applies all of them.
        An unknown name raises ``ValueError``.

        ``pos_tags`` holds the ``(word, UPOS)`` pairs of ``text`` from a part-of-speech
        tagger, as ``tugatagger.TugaTagger.tag(text)`` returns them. The 1911 accent
        guess gives a bare form that is otherwise only a verb form its accent after a
        determiner or a preposition (a historia -> a história), and keeps it bare after a
        clitic pronoun. A tag decides only the words that this rule leaves undecided:
        NOUN or ADJ gives the accent. The target's variety decides when a bare article
        is the article and when it is the pronoun, see
        :func:`rules.accent_guess.guess_accents`.

        An English or Spanish sentence and a code span stay as written, see
        :func:`guard.portuguese_spans`.
        """
        text = unicodedata.normalize("NFC", text)
        # one token with no code character cannot be foreign or code
        if "`" not in text and len(text.split()) < 2 and not any(c in text for c in "/_."):
            return self._convert(text, source, target, variant, features, pos_tags)
        spans = portuguese_spans(text, self.lex)
        if len(spans) == 1 and spans[0][1]:
            return self._convert(text, source, target, variant, features, pos_tags)
        result = self._convert("", source, target, variant, features, pos_tags)
        # align the tags to the words of the whole text once, then give each chunk its own
        tags = iter(accent_guess.align_tags(tokens.words(text), pos_tags or []))
        for chunk, portuguese in spans:
            words = tokens.words(chunk)
            own = [(w, t) for w, t in zip(words, islice(tags, len(words))) if t is not None]
            if not portuguese:
                result.text += chunk
                continue
            part = self._convert(chunk, source, target, variant, features, own)
            result.text += part.text
            result.lossless &= part.lossless
            result.warnings += part.warnings
            result.alternatives.update(part.alternatives)
        return result

    def _convert(
        self,
        text: str,
        source: "str | Norm",
        target: "str | Norm",
        variant: Optional[str],
        features: Optional[Collection[str]],
        pos_tags: Optional[Sequence[Tuple[str, str]]],
    ) -> ConversionResult:
        enabled = _enabled(features)
        src = Norm.parse(source)
        dst = Norm.parse(target)
        if variant is not None:
            variant = variant.lower()
            if variant not in ("pt", "br"):
                raise ValueError(f"variant must be 'pt' or 'br', got {variant!r}")
            # an explicit variant selects the European/Brazilian AO1990 sub-norm
            # (so `convert(t, src, "ao1990", variant="br")` lands on ao1990-br)
            if dst.era == Era.AO1990:
                dst = NORMS[f"ao1990-{variant}"]
        steps = find_path(src, dst)
        # pt-PT text reaches ao1990-br through the divergence edge; there a VOLP row whose
        # bare form is another pt-PT word (fato, the suit) keeps it
        from_pt = dst.id == "ao1990-br" and "volp" in enabled and any(
            name == "ptbr_divergence" and fwd for name, _frm, fwd in steps)
        pt_words = self.lex.ao_br_volp_pt_words if from_pt else {}
        result = ConversionResult(text=text, source=src.id, target=dst.id)
        if not steps:
            return result

        # A token in capitals marks an acronym only in mixed-case text. Text in capitals
        # throughout converts each token like the same word in lowercase. The test reads
        # the words alone: Python counts º and ª as lowercase letters (ART. 2.º).
        is_word = None if "".join(tokens.words(text)).isupper() else self.lex.is_known
        # The c/p form that the official vocabulary of the target variety gives stays as
        # written on every word edge, whatever features run: toward pt-BR the form with the
        # consonant of a VOLP dual (facto, contacto) and a bare form whose consonant form
        # the VOLP rejects (cetro), toward pt-PT the form with the consonant of a pt-PT dual
        # cell (sector, carácter). The 1911 accent guess still reads it (electrodos ->
        # eléctrodos, both VOLP forms).
        # AO1990 Base XXI lets a name keep the spelling it is written in. Toward pt-BR a
        # name whose written form the VOLP lists stays as written, so every edge holds it:
        # an edge before the VOLP step can change it (pt_1973 receptores -> ao1990-pt
        # recetores, which the VOLP rejects). For each word of ``out``, ``written`` holds
        # the word of the source that it comes from.
        wordset = self.lex.wordset
        valid = (self.lex.ao_br_volp_held if dst.id == "ao1990-br"
                 else self.lex.ao_pt_dual_forms if dst.id == "ao1990-pt" else frozenset())
        written = tokens.words(text)
        named = tokens.names(text) if dst.id == "ao1990-br" and "volp" in enabled else [False] * len(written)
        kept = [n and w.lower() in self.lex.ao_br_volp_listed for w, n in zip(written, named)]
        # A word of the modern list (when the target is AO1990), and a word that a row of an
        # AO1990 map converts (colecta, colectas), is decided as it is: only a word that
        # neither decides gets the verb forms of a row (decepcionada, from decepcionar).
        rows = (self.lex.ao_pt_old2new, self.lex.ao_br_old2new)
        decided = [(dst.era == Era.AO1990 and w.lower() in wordset)
                   or any(tokens.lookup_with_plural(w.lower(), t) is not None for t in rows)
                   for w in written]
        if dst.id not in self._valid_verbs:
            self._valid_verbs[dst.id] = {w: w for w in valid if w.endswith("ar")}
        valid_verbs = self._valid_verbs[dst.id]
        held = [k or w.lower() in valid
                or (not d and tokens.lookup_with_ar_forms(w.lower(), valid_verbs) is not None)
                for w, k, d in zip(written, kept, decided)]
        # a locution that loses its hyphens (Base XV) keeps the capital of its proper noun
        locution_names = self.lex.locution_names if dst.era == Era.AO1990 else {}
        out = text
        for edge_name, _frm, forward in steps:
            edge = self._edges[edge_name]
            step_pass = edge.forward if forward else edge.backward
            reversible = edge.reversible_forward if forward else edge.reversible_backward
            guess = edge_name == "reform_1911" and forward and "1911-accent-restore" in enabled
            # the word pass rewrites letters inside each word only, so the tags aligned to
            # the words before it still line up one to one with the words after it
            tags = accent_guess.align_tags(tokens.words(out), pos_tags or []) if guess else []
            own = pt_words if edge_name == "ptbr_divergence" else {}
            # the word before each word of ``out``, for the noun rule of equipe
            previous = ["", *tokens.words(out)] if edge_name == "ptbr_divergence" else []

            def step(i: int, w: str, p: _Pass = step_pass, k: Mapping[str, str] = own) -> Optional[str]:
                if held[i]:
                    return None
                before = previous[i] if previous else ""
                form = k.get(w) or p.apply(w, enabled, decided[i], before)
                return locution_names.get(form, form)

            out, sources = tokens.map_words(out, step, is_word)
            written, held, named, kept, decided = (
                [x[i] for i in sources] for x in (written, held, named, kept, decided))
            if guess:
                variety = "br" if dst.variant == Variant.BR else "pt"
                out = accent_guess.guess_accents(out, self.lex.accent_restore, self.lex.accent_restore_nominal,
                                                 self.lex.accent_restore_singular, tags, variety,
                                                 {i for i, k in enumerate(kept) if k})
            if not reversible:
                result.lossless = False
                direction = "forward" if forward else "backward"
                msg = f"{edge_name} ({direction}) is lexical/lossy"
                if edge.note:
                    msg += f": {edge.note}"
                if msg not in result.warnings:
                    result.warnings.append(msg)

        # Base IV 1º c: the dual cells and the VOLP give the form with the consonant of a
        # word that the source writes with it (liquefacto). A word that the source writes
        # bare, and that the target lists as written, stays (see choose_as_written). For
        # pt-BR the VOLP decides a word it holds before the tugalex dual cells do.
        if dst.era == Era.AO1990:
            br = dst.variant == Variant.BR
            duals = ((self.lex.ao_br_dual_full if br else self.lex.ao_pt_dual_full)
                     if "silent-cp" in enabled else {})
            volp = self.lex.ao_br_volp if br and "volp" in enabled else {}

            # Base XVI: a listed prefix joins its second element. The join runs here, once,
            # on the words of the target, so the VOLP and the dual cells decide each element
            # first (foto-recetores -> foto-receptores -> fotorreceptores). The older norms
            # keep the hyphen (1945 Base XXIX, 1943 Formulário 46 5.º a), so only an AO1990
            # target joins, and a route between two older norms through AO1990 does not.
            # A row of an AO1990 map whose feature is off stays as written (auto-retrato
            # without ao-map-join).
            maps = ((self.lex.ao_pt_old2new, self.lex.ao_pt_row_class),
                    (self.lex.ao_br_old2new, self.lex.ao_br_row_class))

            # a loanword that the vocabulary of the target variety lists with its hyphen
            # keeps it (VOP anti-apartheid, VOLP mini-system)
            loanwords = self.lex.hyphen_loanwords["br" if br else "pt"]

            def join(w: str) -> str:
                if "prefix-rs" not in enabled or tokens.lookup_with_plural(w, loanwords) or any(
                        w in table and f"ao-map-{classes[w]}" not in enabled for table, classes in maps):
                    return w
                return prefixes.ao1990_hyphen_rs(w, co_drops_h=br)

            def choose(w: str, verbs: Optional[bool] = None) -> Optional[str]:
                if verbs is None:
                    verbs = not self.lex.is_listed(w)
                lookup = tokens.lookup_with_ar_forms if verbs else lambda word, table: table.get(word)
                return pt_words.get(w) or lookup(w, volp) or lookup(w, duals)

            # each element of a compound drops its mute c or p as a word does, by the pt-PT
            # map (co-directores -> co-diretores) or by the VOLP (peixe-eléctricos ->
            # peixe-elétricos)
            def drop(w: str) -> str:
                if br:
                    return silent_cp.drop_silent_cp(w, volp, wordset) if volp else w
                return (silent_cp.drop_silent_cp(w, self.lex.ao_pt_old2new, wordset)
                        if "silent-cp" in enabled else w)

            def element(w: str) -> str:
                dropped = drop(w)
                return choose(dropped) or dropped

            # Base IV 1.º c) leaves a dual to the writer: the bare form of a VOLP dual or of
            # a pt-PT dual cell stays (fato, setor), and so does a name that the VOLP lists.
            # Any other word takes the VOLP form.
            duals_as_written = self.lex.ao_br_volp_duals if br else self.lex.ao_pt_dual_full

            def choose_as_written(w: str, name: bool) -> Optional[str]:
                if w in (self.lex.ao_br_volp_listed if name else duals_as_written):
                    return None
                return pt_words.get(w) or volp.get(w)

            def choose_word(i: int, w: str) -> Optional[str]:
                if kept[i]:
                    return None
                if "-" in w:
                    # a compound that the map or the VOLP holds whole drops as one word
                    # (peixe-eléctricos), any other each element on its own (setor-chave)
                    whole = drop(w)
                    form = choose(w) or choose(whole) or (
                        whole if whole != w else "-".join(map(element, w.split("-"))))
                else:
                    form = choose(w, not decided[i]) or w
                # the joined word is one word, and the VOLP or a dual cell decides it
                # (co-factores -> cofactores -> cofatores, codialetos -> codialectos, electro-acústica ->
                # electroacústica -> eletroacústica)
                if (solid := join(form)) != form:
                    form = choose(solid) or element(solid)
                # a word gains no c, p or m (Base IV 2º, omnilingue) from a dual: it has no more than
                # the source wrote
                if sum(map(form.count, "cpm")) > sum(map(written[i].lower().count, "cpm")):
                    form = join(choose_as_written(w, named[i]) or "-".join(
                        choose_as_written(p, named[i]) or p for p in w.split("-")))
                return form

            if volp or duals or "prefix-rs" in enabled:
                out = tokens.map_words(out, choose_word, is_word)[0]

        # the 1943 Formulário joins a prefix that it does not list (46 5.º, 22), so br_1971
        # writes microssistema, as the Pequeno Vocabulário of 1943 writes microssismo. Its
        # 40 lets a firm keep its registered spelling, so a name does not join (a
        # Micro-Sistemas). A loanword that the VOLP lists with its hyphen keeps it
        # (mini-system)
        if dst.id == "br_1971" and "prefix-rs" in enabled:
            capital = tokens.names(out)
            loanwords = self.lex.hyphen_loanwords["br"]
            out = tokens.map_words(
                out, lambda i, w: None if capital[i] or tokens.lookup_with_plural(w, loanwords)
                else prefixes.br_1943_prefix_join(w), is_word)[0]

        # month and season casing depends on the position in the sentence, so it runs on the text
        if "months" in enabled:
            family = "ao1990" if dst.era == Era.AO1990 else dst.variant.value
            out = months.recase_months(out, family)
        result.text = out
        result.alternatives = self._collect_alternatives(text, dst)
        return result

    def permitted_spellings(self, word: str, norm: "str | Norm") -> List[str]:
        """All officially permitted spellings of ``word`` in ``norm``.

        For AO1990 this can be two forms (the PT and BR variants of a Base IV dual or a
        nasal-vowel divergence); for unambiguous words it is a single-element list.
        """
        n = Norm.parse(norm)
        low = word.lower()
        forms = [low]
        if n.era == Era.AO1990:
            lex = self.lex
            if low in lex.dual_pt2br:
                forms = [low, lex.dual_pt2br[low]]
            elif low in lex.dual_br2pt:
                forms = [lex.dual_br2pt[low], low]
            elif low in lex.divergence_pt2br:
                forms = [low, lex.divergence_pt2br[low]]
            elif low in lex.divergence_br2pt:
                forms = [lex.divergence_br2pt[low], low]
        return list(dict.fromkeys(forms))

    # ----------------------------------------------------------- alternatives
    def _collect_alternatives(self, text: str, dst: Norm) -> Dict[str, List[str]]:
        if dst.era != Era.AO1990:
            return {}
        alts: Dict[str, List[str]] = {}
        for w in tokens.words(text):
            forms = self.permitted_spellings(w, dst)
            if len(forms) > 1:
                alts[w.lower()] = forms
        return alts

    # --------------------------------------------------------------- the edges
    def _build_edges(self) -> Dict[str, _Edge]:
        lex = self.lex

        def get(table: Mapping[str, str]) -> WordFn:
            return lambda w: table.get(w, w)

        def ar_forms(table: Mapping[str, str]) -> Callable[[str], Optional[str]]:
            return lambda w: tokens.lookup_with_ar_forms(w, table)

        def ar_step(table: Mapping[str, str]) -> WordFn:
            return lambda w: tokens.lookup_with_ar_forms(w, table) or w

        def ao_row(to_old: Mapping[str, str]):
            return lambda w: f"ao-map-{ao_row_class(to_old[w], w)}"

        def ao_plural_row(table: Mapping[str, str]):
            return lambda w: f"ao-map-{ao_row_class(w, table[w])}"

        def word_map_1911(_w: str) -> str:
            return "1911-word-map"

        def ptbr_divergence(_w: str) -> str:
            return "ptbr-divergence"

        def ptbr_before_ao1990(w: str) -> str:
            # before AO1990 the European norm wrote the consonant too: a pt-PT form that
            # only AO1990 writes (receção) is no older European form (recepção)
            pt = lex.divergence_br2pt.get(w, w)
            return w if pt in lex.ao_pt_new2old else pt

        # -- 1911: the word maps first; the rules are a fallback for other words. They
        #    leave a loanword or a foreign name alone (is_foreign_spelling), and the foreign
        #    words that the VOP or the VOLP lists (data/foreign_words.json), with their -s
        #    plurals and the compounds they form. 1911
        #    also introduced graphic accents the rules can't derive; convert() restores
        #    them after this pass, from the word list and the context (fosforo -> fósforo).
        # the 1945 forms that keep a mute consonant; a pt-PT dual cell is left out, because
        # the 1911 -> 1943 edge does not drop its consonant (perfeccionista)
        kept_1945 = lex.ao_pt_old2new.keys() - lex.ao_pt_dual_forms
        # the 1911 words of the rows toward 1945 and 1943: Formulário VII keeps mm and nn
        # "quando a pronunciação assim o exija [...]: carro, cassa, emmalar, ennegrecer"
        words_1911 = {form: form for form in (*lex.reform1911_to_1945, *lex.reform1911_to_1943)}

        def geminates_1911(w: str) -> str:
            if tokens.lookup_with_ar_forms(w, words_1911) is not None:
                return w
            return reform_1911_geminates(w, lex.wordset, kept_1945)

        reform_1911 = _Edge(
            _Pass(
                steps=[
                    ("1911-digraphs", reform_1911_digraphs),
                    ("1911-geminates", geminates_1911),
                ],
                table=lex.reform1911_forward, table_feature=word_map_1911, plurals=True,
                skip=lambda w: is_foreign_spelling(w) or lex.is_listed_foreign(w),
            ),
            _Pass(steps=[("1911-word-map", lambda w: tokens.per_segment(w, get(lex.etymological_bare_backward)))],
                  table=lex.reform1911_new2old, table_feature=word_map_1911),
            reversible_backward=False,
            note="1911 digraph simplification (ph/th/y) cannot be reversed by rule",
        )

        # -- 1911 -> 1945 (PT) and 1911 -> 1943 (BR): the word rows of the spelling
        #    table, then the rules; rules/edges_1911.py quotes the clause of each. The backward pass
        #    reads the curated rows inverted, as the backward 1911 pass does, and like it
        #    reads no plural. The rules stay one-way: an inverted initial-sc would give
        #    scenoura from cenoura.
        def post_1911_word_map(_w: str) -> str:
            return "post-1911-word-map"

        def from_1911(rows: Mapping[str, str]) -> WordFn:
            # only a form that ends in a, e or o takes the plural -s: the noun scetro
            # (scetros), and not the adverbs quási, tam, quam or the verb forms teem, veem.
            # An -ar verb gives its regular forms (emmalou -> emalou).
            nouns = {form: value for form, value in rows.items() if form[-1:] in "aeo"}

            def read(word: str) -> str:
                parts = tokens._SEGMENT_SEP.split(word)
                if len(parts) > 1 and len({p.removesuffix("s") for p in parts}) == 1:  # tam-tams
                    return word
                return tokens.per_segment(
                    word, lambda p: (rows.get(p) or tokens.lookup_with_plural(p, nouns)
                                     or tokens.lookup_with_ar_forms(p, rows) or p))

            return read

        pt_1911_to_1945 = _Edge(
            _Pass(steps=[
                ("post-1911-word-map", from_1911(lex.reform1911_to_1945)),
                ("initial-sc", edges_1911.drop_initial_sc),
                ("oxytone-em", edges_1911.oxytone_em_acute),
                ("grave-u", edges_1911.drop_grave_u),
                ("differential-1945", lambda w: edges_1911.drop_differential_1945(w, lex.is_listed)),
                ("trema", trema.ao1990_drop_trema),
            ]),
            _Pass(table=lex.reform1911_from_1945, table_feature=post_1911_word_map),
            reversible_backward=False,
            note="the trema cannot be reintroduced by rule",
        )

        br_1911_to_1943 = _Edge(
            _Pass(steps=[
                ("post-1911-word-map", from_1911(lex.reform1911_to_1943)),
                ("initial-sc", edges_1911.drop_initial_sc),
                ("oxytone-em", edges_1911.oxytone_em_acute),
                ("grave-u", edges_1911.grave_u_to_trema),
                ("base-iv", ar_step(lex.base_iv_drop)),
                ("ptbr-divergence", get(lex.divergence_pt2br)),  # connosco->conosco
                ("nasal-vowel", nasal.nasal_vowel_to_br),
            ]),
            _Pass(steps=[
                ("post-1911-word-map", lambda w: tokens.per_segment(w, get(lex.reform1911_bare_backward))),
                ("ptbr-divergence", ptbr_before_ao1990),
                ("base-iv", ar_step(lex.base_iv_drop_reverse)),
                ("nasal-vowel", nasal.nasal_vowel_to_pt),
            ], table=lex.reform1911_from_1943, table_feature=post_1911_word_map),
            reversible_backward=False,
            note="silent-consonant restoration is lexical",
        )

        # -- 1945 <-> 1973 (PT): subtonic-grave removal only. The differential
        #    circumflex (êle->ele) was already abolished for Portugal by the 1945
        #    Convenção (Base XXII), so it must NOT be applied on this edge. Subtonic
        #    graves cannot be reintroduced by rule.
        accent_1973 = _Edge(
            _Pass(steps=[("subtonic-grave", grave_1971.strip_subtonic_grave)]),
            _Pass(),
            reversible_backward=False,
            note="subtonic grave accents cannot be reintroduced by rule",
        )

        # -- 1943 <-> 1971 (BR): differential-circumflex removal (êle->ele,
        #    sôbre->sobre) + subtonic-grave removal + hiatus-trema removal (saüdade->
        #    saudade). The trema after g or q survives until AO1990.
        #    Lei n.º 5.765, de 18 de dezembro de 1971, Art. 1.º: "fica abolido [...] o
        #    acento circunflexo diferencial na letra "e" e na letra "o" da sílaba tônica das
        #    palavras homógrafas de outras em que são abertas a letra "e" e a letra "o",
        #    exceção feita da forma "pôde", que se acentuará por oposição a "pode"". The
        #    table lists words with that accent in the 1943 Formulário (14.ª). Its
        #    inverse is the backward map, except for the forward-only rows (corte, deveras, colheres): they drop the
        #    accent and never restore it. The law abolishes the accent on the word, so each
        #    part of a hyphenated form loses it (fêz-se -> fez-se).
        accent_1971 = _Edge(
            _Pass(steps=[
                ("differential-1971",
                 lambda w: tokens.per_segment(w, get(lex.accent_71_73_old2new))),
                ("subtonic-grave", grave_1971.strip_subtonic_grave),
                ("trema", trema.drop_hiatus_trema),
            ]),
            _Pass(steps=[("differential-1971", get(lex.accent_71_73_new2old))]),
            reversible_backward=False,
            note="subtonic grave accents and the hiatus trema cannot be reintroduced by rule",
        )

        # -- pre-AO90 PT <-> AO1990 PT ---------------------------------------
        ao1990_pt = _Edge(
            _Pass(
                steps=[
                    ("differential", lambda w: ao1990_accents.drop_differential(w, lex.differential_dropped)),
                    ("hyphen-lexical", get(lex.hyphen_dropped_plural)),
                    ("base-iv", ar_step(lex.base_iv_drop)),
                    ("silent-cp", lambda w: silent_cp.drop_silent_cp(w, lex.ao_pt_old2new, lex.wordset)),
                    ("trema", trema.ao1990_drop_trema),
                    ("diphthong-accent", ao1990_accents.ao1990_drop_diphthong_accent),
                    ("hiatus-accent", ao1990_accents.ao1990_drop_hiatus_accent),
                    ("gu-qu-accent", ao1990_accents.ao1990_drop_gu_qu_acute),
                ],
                table=lex.ao_pt_old2new_plural,
                table_feature=ao_plural_row(lex.ao_pt_old2new_plural),
                verbs=ar_forms(lex.ao_pt_old2new),
                verb_feature=lambda old, new: f"ao-map-{ao_row_class(old, new)}",
            ),
            _Pass(
                steps=[
                    ("hyphen-lexical", get(lex.hyphen_dropped_reverse)),
                    ("base-iv", ar_step(lex.base_iv_drop_reverse)),
                    ("silent-cp", lambda w: silent_cp.restore_silent_cp(w, lex.ao_pt_new2old)),
                ],
                table=lex.ao_pt_new2old,
                table_feature=ao_row(lex.ao_pt_new2old),
                verbs=ar_forms(lex.ao_pt_new2old),
                verb_feature=lambda new, old: f"ao-map-{ao_row_class(old, new)}",
            ),
            reversible_backward=False,
            note="dropped accents/consonants are restored from a lexicon, not a rule",
        )

        # -- pre-AO90 BR <-> AO1990 BR ---------------------------------------
        ao1990_br = _Edge(
            _Pass(
                steps=[
                    ("differential", lambda w: ao1990_accents.drop_differential(w, lex.differential_dropped)),
                    ("hyphen-lexical", get(lex.hyphen_dropped_plural)),
                    ("base-iv", lambda w: (tokens.lookup_with_ar_forms(w, lex.base_iv_drop_br, lex.wordset)
                                           or tokens.lookup_with_plural(w, lex.base_iv_drop_br) or w)),
                    ("trema", trema.ao1990_drop_trema),
                    ("diphthong-accent", ao1990_accents.ao1990_drop_diphthong_accent),
                    ("hiatus-accent", ao1990_accents.ao1990_drop_hiatus_accent),
                    ("gu-qu-accent", ao1990_accents.ao1990_drop_gu_qu_acute),
                ],
                table=lex.ao_br_old2new_plural,
                table_feature=ao_plural_row(lex.ao_br_old2new_plural),
                verbs=ar_forms(lex.ao_br_old2new),
                verb_feature=lambda old, new: f"ao-map-{ao_row_class(old, new)}",
            ),
            _Pass(
                steps=[("hyphen-lexical", get(lex.hyphen_dropped_reverse))],
                table=lex.ao_br_new2old,
                table_feature=ao_row(lex.ao_br_new2old),
                verbs=ar_forms(lex.ao_br_new2old),
                verb_feature=lambda new, old: f"ao-map-{ao_row_class(old, new)}",
            ),
            reversible_backward=False,
            note="dropped accents/trema are restored from a lexicon, not a rule",
        )

        # -- AO1990 PT <-> AO1990 BR (lateral divergence) --------------------
        ptbr = _Edge(
            _Pass(steps=[("nasal-vowel", nasal.nasal_vowel_to_br),
                         ("ptbr-divergence", nasal.regist_to_br)],
                  table=lex.divergence_pt2br, table_feature=ptbr_divergence, plurals=True,
                  verbs=ar_forms(lex.divergence_pt2br), verb_feature=lambda _w, _form: "ptbr-divergence",
                  noun_forms=lex.equipe_pt2br, noun_before=lex.equipe_before),
            # a VOLP dual form with the c or p (óptimo, colectivo) drops it where the
            # European norm does not say it (Base IV 1.º b), as from pt_1973
            _Pass(steps=[("nasal-vowel", nasal.nasal_vowel_to_pt),
                         ("silent-cp", lambda w: silent_cp.drop_silent_cp(w, lex.ao_pt_old2new, lex.wordset)),
                         ("ptbr-divergence", nasal.regist_to_pt)],
                  table=lex.divergence_br2pt, table_feature=ptbr_divergence, plurals=True,
                  verbs=ar_forms(lex.divergence_br2pt), verb_feature=lambda _w, _form: "ptbr-divergence",
                  noun_forms=lex.equipe_br2pt, noun_before=lex.equipe_before),
            reversible_backward=False,
            note="a dropped c or p is not restored toward pt-BR",
        )

        return {
            "reform_1911": reform_1911,
            "pt_1911_to_1945": pt_1911_to_1945,
            "br_1911_to_1943": br_1911_to_1943,
            "accent_1973": accent_1973,
            "accent_1971": accent_1971,
            "ao1990_pt": ao1990_pt,
            "ao1990_br": ao1990_br,
            "ptbr_divergence": ptbr,
        }


def _enabled(features: Optional[Collection[str]]) -> FrozenSet[str]:
    if features is None:
        return FEATURES
    if isinstance(features, str):
        raise TypeError("features must be a collection of feature names, not a string")
    enabled = frozenset(features)
    unknown = enabled - FEATURES
    if unknown:
        raise ValueError(
            f"Unknown feature(s): {', '.join(sorted(unknown))}. "
            f"Valid features: {', '.join(sorted(FEATURES))}"
        )
    return enabled


# ------------------------------------------------------------- convenience API
_CONVERTER: Optional[OrthographyConverter] = None


def _converter() -> OrthographyConverter:
    global _CONVERTER
    if _CONVERTER is None:
        _CONVERTER = OrthographyConverter()
    return _CONVERTER


def convert(
    text: str,
    source: "str | Norm",
    target: "str | Norm",
    variant: Optional[str] = None,
    features: Optional[Collection[str]] = None,
    pos_tags: Optional[Sequence[Tuple[str, str]]] = None,
) -> str:
    """Convert ``text`` from ``source`` to ``target`` and return the string.

    ``features`` names the :data:`FEATURES` to apply; ``None`` applies all of them.
    ``pos_tags`` holds the ``(word, UPOS)`` pairs of ``text``; see
    :meth:`OrthographyConverter.convert`. For the full result (warnings, dual-form
    alternatives) use :meth:`OrthographyConverter.convert`.
    """
    return _converter().convert(text, source, target, variant, features, pos_tags).text
