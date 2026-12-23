"""Curated exception lexicons and a wrapper over :mod:`tugalex`.

The deterministic rules in :mod:`desacordo_ortografico.rules` cover the regular,
reversible transforms. Everything that is *irreducibly lexical* lives here:

* AO1990 **Base IV** classification (keep / drop / dual) — see ``data/base_iv.json``;
* the differential-accent and lexicalized-hyphen exception lists;
* the PT<->BR divergence pairs that stay valid under AO1990;
* the spelling table ``data/spelling.json``: the 1911 irregulars (geminates, ch=/k/,
  silent consonants), the pre-1911 archaisms and the bulk AO1990 word maps (Portal da
  Língua Portuguesa data).

Each row of the spelling table maps ``form``, written in the norm ``era``, to ``value``
in the norm ``target``. ``source`` names the entry of the table's ``_sources`` that the row
comes from. The table's ``_about`` says where a 1911 value differs from the 1911 print. A
dual AO1990 cell joins its two forms with ``|``. ``curated`` is true for the 1911 pairs that the
backward 1911 pass inverts and that detect() weighs double. A pre-1911 form whose 1911
form no source decides has rows for its AO1990 forms only: detect() reads it as
evidence, and convert() does not read it. The table is maintained by hand in this
repository, and the ``source`` of each row gives its provenance.

``tugalex`` supplies the word list. It is a hard dependency: without it, :attr:`Lexicon.wordset`
and so every ``convert()`` raise.

The 1911 accent restore keeps a bare form as written when a regular inflection makes
it a word (:func:`_inflection_kinds`). The verb forms follow the Dicionário Priberam
conjugation tables: falar for the -ar present (fala, falas, falamos, falam), the
-ar subjunctive (fale, fales, falemos, falem) and the conditional (falaria); ler for the
conditional of -er verbs (leria); correr for the -eu preterite and the -e present
(correu, corre); servir for the -ia imperfect (servia); dizer for disse. The nominal
forms follow Cunha & Cintra, *Nova Gramática do Português Contemporâneo*, 7.ª ed.,
Lexikon 2017, cap. 8 "Substantivo" (pp. 191-218) and cap. 10 "Adjetivo": the plural
adds -s after a vowel (pai, pais) and -es after r, z and s (mar, mares), and a word
in -o makes its feminine in -a (tanto, tanta; antigo, antigas).

Two pt-PT dual adjectives have a bare form that is also the first person singular of a
verb with one pt-PT spelling. The Vocabulário Ortográfico do Português (VOP, Portal da
Língua Portuguesa) gives the adjectives as pairs: lemma 12090 "infeto - adjetivo ...
variante AO : infecto" and lemma 191893 "interceto - adjetivo ... Portugal ... variante AO
de : intercepto". It gives the verbs as single in Portugal: lemma 37066 "infetar - verbo
... infeto infetas infeta ... variante AO de : infectar ( Brasil)" and lemma 191891
"intercetar - verbo ... Portugal ... interceto intercetas interceta ... variante AO :
interceptar ( Brasil)". So "eu infeto" and "eu interceto" have no form with the
consonant in pt-PT. A rare reading needs a clear signal, otherwise the frequent sense
wins. The verbs are the frequent sense: in wordfreq 3.1.1 (Portuguese, Zipf) the verb
forms infectar 3.02, infectou 2.42, interceptar 3.13 and interceptou 2.87 stand against
the adjective plurals infectos 1.05 and interceptos 0.00. The singular adjective takes the
bare form too, which lemma 12090 and lemma 191893 also give for pt-PT.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
from functools import cached_property
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple

_DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def deaccent(word: str) -> str:
    """Strip graphic accents but keep ç: 'fósforo' -> 'fosforo'; 'maçã' -> 'maça'."""
    # keep the combining cedilla (U+0327); drop every other combining mark
    out = "".join(
        c for c in unicodedata.normalize("NFD", word)
        if not unicodedata.combining(c) or c == "\u0327"
    )
    return unicodedata.normalize("NFC", out)


def _letters(word: str) -> str:
    """Drop every diacritic: 'agüentar' -> 'aguentar', 'ação' -> 'acao'."""
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


#: The form without the consonant of these pt-PT map rows is also a more frequent word of
#: its own, so it never gains the consonant: contrato (a contract) beside contracto
#: (contracted), retrato (a portrait) beside retracto (a retraction), trato (from tratar,
#: maus tratos) beside tracto (a tract). Priberam gives corretor (a broker) as its own word
#: beside corrector (one who corrects), edital and retor (a teacher of rhetoric) with one
#: spelling, and rector as the old form of reitor. The verb retratar (Priberam: "Fazer o
#: retrato de", beside retratar "Tornar a tratar" and the retract sense, "Grafia anterior ao
#: Acordo Ortográfico de 1990: retractar") is the portray sense in the frequent reading, and
#: the VOP lists it with one spelling (lemma 2254), so it never gains the consonant.
_CP_HOMOGRAPHS = frozenset({"contrato", "retrato", "retratar", "trato", "corretor", "edital", "retor"})

#: The bare forms of pt-PT dual cells that are also a verb form of a verb with one pt-PT
#: spelling (see the module docstring). The dual step leaves these forms as written. Their
#: plurals are no verb forms, so infetos still gains the c.
_SINGLE_SPELLING_VERB_FORMS = frozenset({"infeto", "interceto"})


#: Irregular verb forms the word list lacks, which no inflection rule derives.
#: dizer: "ele disse" (Dicionário Priberam, conjugação de dizer, pretérito perfeito).
_IRREGULAR_FORMS = frozenset({"disse"})


def _inflection_kinds(word: str, words: Set[str]) -> FrozenSet[str]:
    """Return the kinds of regular inflection that make ``word`` a form of ``words``.

    The word list holds lemmas more than inflections, so an inflected form can look
    unattested. ``"verb"``: an irregular form, the -eu/-ou/-iu preterite (correr ->
    correu), the -ia imperfect and the -e present of -er/-ir verbs (servir -> servia,
    correr -> corre), the -a/-as/-amos/-am present and the -e/-es/-emos/-em subjunctive of
    -ar verbs (historiar -> historia, parar -> paramos), and the conditional, a stem +
    -ar/-er/-ir + ia (ler -> leria; the noun ar does not count, so aria is no verb form).
    ``"plural"``: a vowel + s plural (pai -> pais). ``"nominal"``: the -es plural
    after r, z or s (mar -> mares), the feminine plural (antigo -> antigas) and the
    feminine singular (tanto -> tanta). The sources are in the module docstring.
    """
    kinds = set()
    if word in _IRREGULAR_FORMS:
        kinds.add("verb")
    for ending, infinitive in (("eu", "er"), ("ou", "ar"), ("iu", "ir")):
        if word.endswith(ending) and word[:-2] + infinitive in words:
            kinds.add("verb")
    if word.endswith("ia") and (word[:-2] + "er" in words or word[:-2] + "ir" in words):
        kinds.add("verb")
    if word.endswith("e") and (word[:-1] + "er" in words or word[:-1] + "ir" in words):
        kinds.add("verb")
    for ending in ("a", "as", "amos", "am", "e", "es", "emos", "em"):
        if word.endswith(ending) and word[:-len(ending)] + "ar" in words:
            kinds.add("verb")
    if word.endswith(("aria", "eria", "iria")) and len(word) > 4 and word[:-2] in words:
        kinds.add("verb")
    if word.endswith("s") and word[-2:-1] in ("a", "e", "i", "o", "u") and word[:-1] in words:
        kinds.add("plural")
    if word.endswith("es") and word[-3:-2] in ("r", "z", "s") and word[:-2] in words:
        kinds.add("nominal")
    if word.endswith("as") and word[:-2] + "o" in words:
        kinds.add("nominal")
    if word.endswith("a") and word[:-1] + "o" in words:
        kinds.add("nominal")
    return frozenset(kinds)


#: The vowels after which the plural adds -s (cap. 8, see the module docstring).
_PLURAL_VOWELS = frozenset("aeiou")
#: The grave, the acute and the circumflex, the three accents of cap. 4 p. 78. An
#: accent before a final -ão marks a paroxytone: "Se é átona a sílaba onde figura o
#: til, acentua-se graficamente a predominante: acórdão, bênção, órfã" (p. 86).
_ACCENTS = frozenset("\u0300\u0301\u0302")


#: A VOLP quote that ends with a form the VOLP does not list ("abstrato adj. s.m.; no abstracto").
_VOLP_NO_FORM = re.compile(r"^VOLP: [^|]*; no (\S+)$")
#: A plural that a VOLP quote names ("caráter s.m.; pl. caracteres"). "pl. (ó)" names no
#: plural: it gives the open vowel of the plural ("afetuoso (ô) adj.; f. (ó); pl. (ó)").
_VOLP_PLURAL = re.compile(r"\bpl\. [\w-]")
#: A VOLP quote of two entries for one word with no note on a reading ("fato s.m. |
#: facto s.m."). A vowel note on each side gives no reading ("; f. (ó); pl. (ó)"). A
#: note of the data file can follow the two entries ("; the adjective in every row"). A
#: gloss, a "cf.", a "no" form or a second VOLP quote is a note on a reading.
_VOLP_ENTRY = r'\S+ (?:\([^)]*\) )?[^;|"(]*?(?:; (?:f|pl)\. \([óô]\))*'
_VOLP_DUAL = re.compile(rf'^VOLP: {_VOLP_ENTRY} \| {_VOLP_ENTRY}(?:; (?!cf\.)(?!.*VOLP:)(?!.*\bno \S+$)[^"]*)?$')


#: The p that AO1990 Base IV 1.º d) drops from mpc, mpç and mpt, with the m that becomes n.
_MP_BEFORE_C_T = re.compile(r"mp(?=[cçt])")


def _one_more_consonant(bare: str, full: str) -> bool:
    """True when ``full`` is ``bare`` with one c or p inserted (abstrato, abstracto), or
    with the p of an mpc, mpç or mpt that ``bare`` writes as nc, nç or nt (sumptuoso,
    suntuoso)."""
    return any(full[:i] + full[i + 1:] == bare for i, c in enumerate(full) if c in "cp") \
        or any(full[:m.start()] + "n" + full[m.end():] == bare for m in _MP_BEFORE_C_T.finditer(full))


#: The classes of an AO1990 word-map row, see :func:`ao_row_class`.
AO_ROW_CLASSES = ("consonant", "diacritic", "trema", "join", "locution")


def ao_row_class(old: str, new: str) -> str:
    """Classify an AO1990 old -> new row by what it changes.

    ``locution``: the new form has a space (Base XV, acha-de-armas -> acha de armas);
    ``join``: a hyphen goes and the parts fuse (auto-retrato -> autorretrato);
    ``trema``: only diacritics change and the ü goes (lingüiça -> linguiça);
    ``diacritic``: only other diacritics change (idéia -> ideia, pêlo -> pelo);
    ``consonant``: the letters change (acção -> ação).
    """
    if " " in new:
        return "locution"
    if old.count("-") != new.count("-"):
        return "join"
    if deaccent(old) == deaccent(new):
        return "trema" if "ü" in old and "ü" not in new else "diacritic"
    return "consonant"


def _load(name: str) -> Any:
    with open(os.path.join(_DATA_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


class Lexicon:
    """Loads the curated data files and exposes ready-to-use lookup maps."""

    # ------------------------------------------------------- raw data files
    @cached_property
    def _base_iv(self) -> dict:
        return _load("base_iv.json")

    @cached_property
    def _differential(self) -> dict:
        return _load("differential_accents.json")

    @cached_property
    def _hyphens(self) -> dict:
        return _load("lexicalized_hyphens.json")

    @cached_property
    def _divergences(self) -> dict:
        return _load("ptbr_divergences.json")

    @cached_property
    def _spelling(self) -> List[Dict[str, Any]]:
        return _load("spelling.json")["rows"]

    @cached_property
    def _accent_71_73(self) -> dict:
        return _load("accent_reform_1971_73.json")

    @cached_property
    def _volp_br(self) -> List[Dict[str, str]]:
        return _load("volp_ao1990_br.json")

    @cached_property
    def _sister_data(self) -> dict:
        data = _load("sister_markers.json")
        for spec in data["languages"].values():
            spec["words"] = frozenset(spec.get("words", ()))
        data["portuguese_function_words"] = frozenset(data["portuguese_function_words"])
        return data

    @cached_property
    def sister_markers(self) -> dict:
        return self._sister_data["languages"]

    @cached_property
    def portuguese_function_words(self) -> FrozenSet[str]:
        return self._sister_data["portuguese_function_words"]

    @cached_property
    def portuguese_counters(self) -> Tuple[List[Tuple[str, FrozenSet[str], float, "re.Pattern"]],
                                           FrozenSet[str], "re.Pattern"]:
        """Per language with ``portuguese_counter``: its key, words, threshold and token-marker
        regex; the union of the words; the union of the token-marker regexes. A language
        with no token markers gets a regex that never matches."""
        counted = [(key, spec["words"], spec["threshold"],
                    re.compile("|".join(m["pattern"] for m in spec.get("markers", ())) or "(?!)"))
                   for key, spec in self.sister_markers.items() if spec.get("portuguese_counter")]
        evidence = frozenset().union(*(words for _, words, _, _ in counted))
        return counted, evidence, re.compile("|".join(rx.pattern for *_, rx in counted) or "(?!)")

    # ------------------------------------------------------------ tugalex
    @cached_property
    def tuga(self):
        """The :class:`tugalex.TugaLexicon` that supplies the word list."""
        from tugalex import TugaLexicon

        return TugaLexicon()

    # ---------------------------------------------------- the spelling table
    def _ao_cells(self, era: str, target: str) -> Dict[str, List[str]]:
        """The AO1990 cells of the spelling table: old form -> its AO1990 forms."""
        return {r["form"]: r["value"].split("|") for r in self._spelling
                if r["era"] == era and r["target"] == target}

    @cached_property
    def ao_pt_old2new(self) -> Dict[str, str]:
        return _clean_ao_map(self._ao_cells("pt_1973", "ao1990-pt"))

    @cached_property
    def ao_br_old2new(self) -> Dict[str, str]:
        return _clean_ao_map(self._ao_cells("br_1971", "ao1990-br"))

    @cached_property
    def ao_pt_old2new_plural(self) -> Dict[str, str]:
        return _with_plurals(self.ao_pt_old2new)

    @cached_property
    def ao_br_old2new_plural(self) -> Dict[str, str]:
        return _with_plurals(self.ao_br_old2new)

    @cached_property
    def ao_pt_row_class(self) -> Dict[str, str]:
        """The :func:`ao_row_class` of each ``ao_pt_old2new`` row, keyed by old form."""
        return {old: ao_row_class(old, new) for old, new in self.ao_pt_old2new.items()}

    @cached_property
    def ao_br_row_class(self) -> Dict[str, str]:
        """The :func:`ao_row_class` of each ``ao_br_old2new`` row, keyed by old form."""
        return {old: ao_row_class(old, new) for old, new in self.ao_br_old2new.items()}

    @cached_property
    def ao_pt_new2old(self) -> Dict[str, str]:
        out = self._ao_new2old(self.ao_pt_old2new)
        for word in _CP_HOMOGRAPHS:
            out.pop(word, None)
            out.pop(_plural(word), None)
        return out

    @cached_property
    def ao_br_new2old(self) -> Dict[str, str]:
        return self._ao_new2old(self.ao_br_old2new)

    @cached_property
    def ao_pt_dual_full(self) -> Dict[str, str]:
        """The dual cells of the pt-PT AO1990 map (Base IV 1º c): the form without the
        consonant -> the form with it, and the same for their plurals. The bare forms in
        _SINGLE_SPELLING_VERB_FORMS are left out; their plurals stay."""
        out = _dual_full(self._ao_cells("pt_1973", "ao1990-pt"), _CP_HOMOGRAPHS)
        for word in _SINGLE_SPELLING_VERB_FORMS:
            out.pop(word, None)
        return out

    @cached_property
    def ao_pt_dual_forms(self) -> FrozenSet[str]:
        """The forms with the consonant of :attr:`ao_pt_dual_full` (sector, sectores)."""
        return frozenset(self.ao_pt_dual_full.values())

    @cached_property
    def ao_br_dual_full(self) -> Dict[str, str]:
        """The dual cells of the pt-BR AO1990 map, as :attr:`ao_pt_dual_full`."""
        return _dual_full(self._ao_cells("br_1971", "ao1990-br"))

    @cached_property
    def ao_br_volp(self) -> Dict[str, str]:
        """A pt-BR AO1990 word -> its form in the ABL Vocabulário Ortográfico da Língua
        Portuguesa (VOLP), from ``data/volp_ao1990_br.json``. Each row quotes its VOLP entry.

        Where the VOLP lists both forms of one word, the row gives the form with the
        consonant ("fato s.m. | facto s.m.": fato -> facto). Where it lists one form, the
        row gives that form ("cofator adj. s.m.; no cofactor": cofator stays), and the
        form with the consonant that the quote rejects takes it too (cofactor -> cofator).
        Two entries that point to each other with "cf." are two words (ótica, óptica):
        each maps to itself. Each pair holds for its regular plural too (cofactores ->
        cofatores), see :func:`_plural`, unless a row names the plural or the quote gives
        it ("caráter s.m.; pl. caracteres"). A row that names silver-corpus rows decides
        the sense of those sentences only, so it is left out. So is a row marked "one
        reading": its quote gives the form with the consonant for one reading of the token
        only ("coator (ô) adj. s.m. | coactor (ô) s.m.", "never the verb faturar"), and the
        bare form, valid for every reading, stays.
        """
        decided: Dict[str, str] = {}
        plurals: Dict[str, str] = {}
        for row in self._volp_br:
            if row["rows"] != "*" or row["pair"] == "one reading" or row["form"] in self._mute_cp:
                continue
            token, form = row["token"], row["form"]
            if row["pair"] == "two words":
                pairs = [(w, w) for w in (token, form, row["european"])]
            else:
                pairs = [(token, form)]
                rejected = _VOLP_NO_FORM.match(row["source"])
                if rejected and form == token:
                    # the quote names the lemma (no abstracto); the European column names
                    # the inflected form of the row (abstractas)
                    pairs += [(full, token) for full in (rejected.group(1), row["european"])
                              if _one_more_consonant(token, full)]
            for word, target in pairs:
                decided.setdefault(word, target)
                plural = _plural(word), _plural(target)
                if None not in plural and not _VOLP_PLURAL.search(row["source"]):
                    plurals.setdefault(*plural)
        return {**plurals, **decided}

    @cached_property
    def ao_br_volp_pt_words(self) -> Dict[str, str]:
        """The VOLP rows whose bare form is another word in pt-PT text, for a pt-PT source.

        pt-PT writes only the form with the consonant of a Base IV dual of
        ``data/base_iv.json`` (facto, contacto), so a pt-PT fato is the suit, not the
        fact. For such a row the bare form stays and the pt-PT form takes the VOLP form:
        fato -> fato, facto -> facto, and the same for the regular plurals. A pt-PT dual
        cell (setorial, sectorial) makes the bare form the same word, so its row applies.
        """
        pt_only: Dict[str, str] = {}
        for pt, br in self.dual_pt2br.items():
            pt_only[pt] = br
            plural = _plural(pt), _plural(br)
            if None not in plural:
                pt_only.setdefault(*plural)
        out: Dict[str, str] = {}
        for row in self._volp_br:
            token, form, european = row["token"], row["form"], row["european"]
            if (row["rows"] == "*" and row["pair"] == "one word" and form != token
                    and pt_only.get(european) == token and token not in self.ao_pt_dual_full):
                out[token] = token
                out[european] = form
        return out

    @cached_property
    def ao_br_volp_duals(self) -> FrozenSet[str]:
        """The bare forms of the VOLP duals: the token of each row whose quote lists the
        bare form and the form with the consonant as two entries for one word, with no
        note on a reading ("fato s.m. | facto s.m."), and its regular plural. AO1990 Base
        IV 1.º c) leaves the choice to the writer, so a conversion to ao1990-br keeps such
        a token as written. A quote with a note on a reading ("profiláctico adj.;
        profilático s.m. is a noun only") gives nothing."""
        out: Set[str] = set()
        for row in self._volp_br:
            token = row["token"]
            if (row["rows"] == "*" and row["pair"] == "one word" and _VOLP_DUAL.match(row["source"])
                    and _one_more_consonant(token, row["form"])):
                out |= {token, _plural(token)} - {None}
        return frozenset(out)

    @cached_property
    def ao_br_volp_listed(self) -> FrozenSet[str]:
        """The pt-BR AO1990 forms that the VOLP lists, from the rows of
        ``data/volp_ao1990_br.json`` whose source quotes the VOLP.

        A row gives its form ("receptores", from "VOLP: receptor (ô) adj. s.m.; no
        recetor"). A quote with two entries gives the headword on each side of the "|"
        ("suntuoso (ô) adj. | sumptuoso (ô) adj."). A row also gives its token or its
        European form where that word is the form with one c or p more or fewer, unless
        the quote rejects it: the quote ends in "; no" and a form (the bare form of
        recetores stays out), or it names that word after "no" ("with no Egipto"). So
        both forms of a dual count, in every inflection the rows hold ("abjeto adj. s.m.
        | abjecto adj. s.m." for abjeta and abjecta), and so do two entries for one
        spelling ("desinfectório adj. s.m.; desinfetório s.m. is a noun only"). Each
        form also gives its regular plural (:func:`_plural`), or the plural that the
        quote names ("caráter s.m.; pl. caracteres"). Rows that quote Priberam or no
        source give nothing.
        """
        listed: Set[str] = set()
        for row in self._volp_br:
            source = row["source"]
            if not source.startswith("VOLP: "):
                continue
            form = row["form"]
            forms = {form}
            if "|" in source:
                forms |= {w.lower() for w in re.findall(r"(?:^VOLP: |\| )([^\s;,]+)", source)}
            if not _VOLP_NO_FORM.match(source):
                rejected = {w.strip('.,;"').lower() for w in re.findall(r"\bno (\S+)", source)}
                forms |= {w for w in (row["token"], row["european"]) if w not in rejected
                          and (_one_more_consonant(w, form) or _one_more_consonant(form, w))}
            plural = re.search(r"\bpl\. ([\w-]+)", source)
            listed |= forms
            listed |= {plural.group(1)} if plural else {_plural(w) for w in forms} - {None}
        return frozenset(listed)

    @cached_property
    def ao_br_volp_held(self) -> FrozenSet[str]:
        """The c/p forms of :attr:`_volp_br` that a conversion to ao1990-br keeps as
        written: the form with the consonant of a dual ("conjetura s.f. | conjectura
        s.f."), and the bare form where the VOLP rejects the form with the consonant
        ("cetro s.m.; no ceptro"), each with the plural that the VOLP lists. A "two
        words" row (cf.), a "one reading" row and a row for named rows hold nothing."""
        held = set()
        for row in self._volp_br:
            if row["rows"] != "*" or row["pair"] != "one word" or not row["source"].startswith("VOLP: "):
                continue
            form, rejected = row["form"], _VOLP_NO_FORM.match(row["source"])
            if _one_more_consonant(row["token"], form) or (
                    rejected and _one_more_consonant(form, rejected.group(1).strip('.,;"').lower())):
                held |= {form, _plural(form)}
        return frozenset(held & self.ao_br_volp_listed) - self._mute_cp

    def _ao_new2old(self, old2new: Dict[str, str]) -> Dict[str, str]:
        """Invert an AO1990 word map. The bare form of a dropped differential accent
        is also a proclitic (para, pelo: Base IX 9.o), so only the forms in
        ``differential_restore`` get their accent back, and their plurals stay (peras: Acordo
        de 1945, Base XXII). Every other row also maps the regular plural of its new form to
        the plural of its old form (:func:`_plural`)."""
        out = _invert(old2new)
        for bare in self.differential_dropped.values():
            out.pop(bare, None)
        for new, old in list(out.items()):
            plural = _plural(new), _plural(old)
            if None not in plural:
                out.setdefault(*plural)
        out.update(self.differential_restore)
        return out

    @cached_property
    def wordset(self) -> Set[str]:
        """All known modern Portuguese word forms (lowercase), for rule validation.

        Sourced from the tugalex word list (Portal da Língua Portuguesa) plus the AO and
        1911 map values. Used to keep deterministic rules honest: a rule only fires if
        its output is an attested word.
        """
        words: Set[str] = set()
        words.update(self.ao_pt_old2new.values())
        words.update(self.ao_br_old2new.values())
        words.update(self.reform1911_old2new.values())
        for region in ("lbx", "rjx"):
            words.update(w.lower() for w in self.tuga.get_wordlist(region))
        out = {w.lower() for w in words if w and " " not in w}
        # enrich with regular gender/number variants of the modern (consonant-dropped)
        # forms, so the silent-c/p rule generalises to inflections the source list omits
        # (coletivo -> coletiva/coletivos/coletivas, hence colectiva -> coletiva).
        sources = (set(self.base_iv_drop.values()) | set(self.ao_pt_old2new.values())
                   | set(self.ao_br_old2new.values()))
        for w in sources:
            if w.endswith("o"):
                out |= {w[:-1] + "a", w + "s", w[:-1] + "as"}
            elif w.endswith("a"):
                out |= {w[:-1] + "o", w + "s", w[:-1] + "os"}
        return out

    @cached_property
    def _known_letters(self) -> Set[str]:
        """The letters, without diacritics, of every word form the converter knows: the
        word set plus both sides of its word maps and exception lists."""
        words = set(self.wordset) | self.base_iv_keep | self.differential_kept
        for table in (self.ao_pt_old2new, self.ao_br_old2new, self.reform1911_old2new,
                      self.base_iv_drop, self.dual_pt2br, self.dual_br2pt,
                      self.differential_dropped, self.hyphen_dropped,
                      self.divergence_pt2br, self.divergence_br2pt, self.accent_71_73_old2new):
            words |= set(table) | set(table.values())
        return {_letters(w.lower()) for w in words}

    def is_known(self, word: str) -> bool:
        """True when ``word``, diacritics aside, is a word form the converter knows.

        Diacritics aside, because the rules add or drop them (agüentar -> aguentar). The
        word list holds base forms, so a regular plural or feminine of a known word counts
        too (económica, insectos). Verb forms do not: they would take acronyms (BES). A
        word in capitals that is not known is an acronym (IPTU).
        """
        letters = _letters(word)
        known = self._known_letters
        return letters in known or bool({"nominal", "plural"} & _inflection_kinds(letters, known))

    def is_listed(self, word: str) -> bool:
        """True when ``word``, accents and all, is in :attr:`wordset`, or is a regular
        plural or feminine of a word in it (aldeia, toda; not aldea, which only the
        letters of aldeã spell)."""
        return word in self.wordset or bool(
            {"nominal", "plural"} & _inflection_kinds(word, self.wordset))

    @cached_property
    def _accent_candidates(self) -> Dict[str, Tuple[str, FrozenSet[str]]]:
        """Map an unaccented form to its unique accented word and the inflection kinds
        (see :func:`_inflection_kinds`) that also make the bare form a word.

        A word with a tilde has two bare forms: one without the accents and the tilde
        (orgao, bençao) and one that keeps the tilde (orgão, benção). A bare form of under
        four letters, a bare form that is itself on the word list, and a bare form that
        deaccents from two accented words are left out. The plural in -s of each
        vowel-final candidate except an oxytone in -ão is added, unless its letters spell
        a word or deaccent from one, and it keeps the verb kind of its singular.
        """
        by_bare: Dict[str, Set[str]] = {}
        bare_words: Set[str] = set()
        for wl in self.wordset:
            d = deaccent(wl)
            by_bare.setdefault(d, set()).add(wl)
            # the tilde marks nasality and is no accent (cap. 4 p. 78-79), so the
            # form without the accents alone is a key too: orgão -> órgão
            nasal = unicodedata.normalize("NFC", "".join(
                c for c in unicodedata.normalize("NFD", wl) if c not in _ACCENTS))
            if nasal != d:
                by_bare.setdefault(nasal, set()).add(wl)
            if nasal == wl:
                bare_words.add(wl)
        out: Dict[str, Tuple[str, FrozenSet[str]]] = {}
        for bare, forms in by_bare.items():
            if len(bare) < 4 or bare in bare_words:
                continue
            accented = forms - {bare}
            if len(accented) == 1:
                out[bare] = (next(iter(accented)), _inflection_kinds(bare, bare_words))
        # the word list holds singulars; a vowel-final singular makes its plural in -s.
        # An oxytone in -ão follows its own rules (alemão, alemães) and is left out; a
        # paroxytone, which carries a written accent before -ão, adds -s. The -s form of
        # a present, imperfect or conditional verb form is the second person of the same
        # tense (corre, corres; servia, servias), so the plural keeps the verb reading.
        for bare, (form, kinds) in list(out.items()):
            plural = bare + "s"
            last_element = form.replace(" ", "-").rsplit("-", 1)[-1]
            stem_marks = _ACCENTS.intersection(unicodedata.normalize("NFD", last_element))
            oxytone_ao = form.endswith("ão") and not stem_marks
            if bare[-1] in _PLURAL_VOWELS and not oxytone_ao and plural not in by_bare:
                out[plural] = (form + "s", _inflection_kinds(plural, bare_words) | (kinds & {"verb"}))
        return out

    @cached_property
    def accent_restore(self) -> Dict[str, str]:
        """Map an unaccented word to its unique accented modern form.

        Used to re-supply the graphic accents that the 1911 reform introduced but the
        deterministic digraph/geminate rules cannot derive (phosphoro->fosforo->fósforo).
        A bare form that is itself a word stays as written ('para'/'pára',
        'esta'/'está'), and so does a regular inflection of a word: 'correu' is the
        preterite of 'correr', not a bare 'corréu'.
        """
        return {b: f for b, (f, kinds) in self._accent_candidates.items() if not kinds}

    @cached_property
    def accent_restore_nominal(self) -> Dict[str, str]:
        """The bare forms that only a verb inflection makes a word ('historia' of
        'historiar'). The accented form is right when the word is a noun or an adjective
        ('história')."""
        return {b: f for b, (f, kinds) in self._accent_candidates.items() if kinds == {"verb"}}

    @cached_property
    def accent_restore_singular(self) -> Dict[str, str]:
        """The bare forms that only a vowel + s plural makes a word ('pais' of 'pai').
        The accented form is right after a singular determiner ('o país')."""
        return {b: f for b, (f, kinds) in self._accent_candidates.items() if kinds == {"plural"}}

    @cached_property
    def cp_keep_pt(self) -> Set[str]:
        """Words whose c/p in a -ct-/-pt-/-cç-/-pç- cluster is pronounced in European
        Portuguese and therefore kept (Base IV 'keep' plus the PT side of the duals)."""
        return set(self.base_iv_keep) | set(self.dual_pt2br)

    # ----------------------------------------------------------- Base IV
    @cached_property
    def base_iv_keep(self) -> Set[str]:
        return {w.lower() for w in self._base_iv["keep"]}

    @cached_property
    def base_iv_drop(self) -> Dict[str, str]:
        return {k.lower(): v.lower() for k, v in self._base_iv["drop"].items()}

    @cached_property
    def _mute_cp(self) -> FrozenSet[str]:
        """The forms with the c/p of :attr:`base_iv_drop`, and their plurals."""
        return frozenset(w for k in self.base_iv_drop for w in (k, _plural(k)) if w)

    @cached_property
    def base_iv_drop_br(self) -> Dict[str, str]:
        """The mute c/p words of pt-BR: :attr:`base_iv_drop` and every VOLP word whose
        only valid form lacks the consonant (efetivo, "no efectivo"; abstrato, "no
        abstracto"), each with its regular plural, and the feminine of an adjective in -o (only where the
        VOLP row of the masculine marks "adj."). The 1943
        Formulário, IV, 16 writes no consonant that the speaker does not say. AO1990 Base IV
        1º b names ação, acionar, afetivo, aflição, aflito, ato, coleção, coletivo, direção,
        diretor, exato, objeção, adoção, adotar, batizar, Egito and ótimo. The other words
        of the drop list of ``base_iv.json`` (afecto, excepto) are the curator's extension."""
        volp = {old: new for old, new in self.ao_br_volp.items()
                if _one_more_consonant(new, old) and old not in self.ao_br_volp_listed}
        adjectives = {row[k] for row in self._volp_br if re.search(r"\badj\.", row["source"]) for k in ("token", "european")}
        feminine = {old[:-1] + "a": new[:-1] + "a" for old, new in volp.items()
                    if old.endswith("o") and new.endswith("o") and old in adjectives}
        return {**feminine, **volp, **self.base_iv_drop}

    @cached_property
    def base_iv_drop_reverse(self) -> Dict[str, str]:
        return _invert(self.base_iv_drop)

    @cached_property
    def base_iv_dual(self) -> List[Dict[str, str]]:
        return self._base_iv["dual"]

    @cached_property
    def dual_pt2br(self) -> Dict[str, str]:
        return {d["pt"].lower(): d["br"].lower() for d in self.base_iv_dual}

    @cached_property
    def dual_br2pt(self) -> Dict[str, str]:
        return {d["br"].lower(): d["pt"].lower() for d in self.base_iv_dual}

    # ------------------------------------------------- differential accents
    @cached_property
    def differential_dropped(self) -> Dict[str, str]:
        return {k.lower(): v.lower() for k, v in self._differential["dropped"].items()}

    @cached_property
    def differential_restore(self) -> Dict[str, str]:
        return {k.lower(): v.lower() for k, v in self._differential["restore"].items()}

    @cached_property
    def differential_kept(self) -> Set[str]:
        return {w.lower() for w in self._differential["kept"]}

    # ------------------------------------------------- lexicalized hyphens
    @cached_property
    def hyphen_dropped(self) -> Dict[str, str]:
        return {k.lower(): v.lower() for k, v in self._hyphens["dropped"].items()}

    @cached_property
    def hyphen_dropped_plural(self) -> Dict[str, str]:
        return _with_plurals(self.hyphen_dropped)

    @cached_property
    def hyphen_dropped_reverse(self) -> Dict[str, str]:
        return _invert(self.hyphen_dropped_plural)

    @cached_property
    def hyphen_loanwords(self) -> Dict[str, Dict[str, str]]:
        """The hyphenated loanwords of ``data/hyphen_loanwords.json`` for each variety
        ("pt" from the VOP, "br" from the VOLP), each mapped to itself so that
        :func:`rules.tokens.lookup_with_plural` reads them. A row also gives its English plural,
        the form with a final -s (mini-systems), which the Portuguese plurals of
        :func:`rules.tokens.lookup_with_plural` do not reach."""
        out: Dict[str, Dict[str, str]] = {"pt": {}, "br": {}}
        for row in _load("hyphen_loanwords.json")["rows"]:
            for form in (row["form"], row["form"] + "s"):
                out[row["variety"]][form] = form
        return out

    @cached_property
    def locution_names(self) -> Dict[str, str]:
        """The AO1990 locutions of ``data/locution_names.json`` that hold a proper noun,
        keyed by the form in lowercase (bálsamo do canadá -> bálsamo do Canadá)."""
        return {row["form"].lower(): row["form"] for row in _load("locution_names.json")["rows"]}

    @cached_property
    def foreign_words(self) -> FrozenSet[str]:
        """The foreign words of ``data/foreign_words.json``, which the 1911 rules leave as
        written (apartheid, hall, byte)."""
        return frozenset(row["form"] for row in _load("foreign_words.json")["rows"])

    def is_listed_foreign(self, word: str) -> bool:
        """True when ``word`` or one of its hyphen segments is a listed foreign word or
        its -s plural (halls, affaires, hall-de-entrada)."""
        return any(seg in self.foreign_words or seg.removesuffix("s") in self.foreign_words
                   for seg in re.split(r"[-'’]", word.lower()))

    # ----------------------------------------------------- PT<->BR divergence
    @cached_property
    def divergence_pt2br(self) -> Dict[str, str]:
        out: Dict[str, str] = {}
        for group in ("nasal_vowel", "other"):
            for d in self._divergences.get(group, []):
                out[d["pt"].lower()] = d["br"].lower()
        out.update(self.dual_pt2br)
        return out

    @cached_property
    def divergence_br2pt(self) -> Dict[str, str]:
        return _invert(self.divergence_pt2br)

    @cached_property
    def equipe_pt2br(self) -> Dict[str, str]:
        return {r["pt"]: r["br"] for r in self._divergences["equipe_noun"]["rows"]}

    @cached_property
    def equipe_br2pt(self) -> Dict[str, str]:
        return _invert(self.equipe_pt2br)

    @cached_property
    def equipe_before(self) -> FrozenSet[str]:
        """The words that, before equipa or equipe, mark a noun and not a verb form."""
        return frozenset(self._divergences["equipe_noun"]["before"])

    # ------------------------------------------------------- 1911 irregulars
    def _reform1911_rows(self) -> List[Dict[str, Any]]:
        return [r for r in self._spelling
                if r["era"] == "etymological" and r["target"] == "reforma_1911"]

    @cached_property
    def reform1911_old2new(self) -> Dict[str, str]:
        """The curated pre-1911 -> 1911 pairs, in table order. The backward 1911 pass
        inverts these pairs only: several archaic forms share one modern form
        (architectura, architetura)."""
        return {r["form"]: r["value"] for r in self._reform1911_rows() if r["curated"]}

    @cached_property
    def reform1911_forward(self) -> Dict[str, str]:
        """Every pre-1911 -> 1911 row of the spelling table: the forward 1911 word map."""
        return {r["form"]: r["value"] for r in self._reform1911_rows()}

    @cached_property
    def pre1911_forms(self) -> FrozenSet[str]:
        """Every pre-1911 form of the spelling table, the pre-1911 evidence of detect()."""
        return frozenset(r["form"] for r in self._spelling if r["era"] == "etymological")

    @cached_property
    def reform1911_new2old(self) -> Dict[str, str]:
        return _invert(self.reform1911_old2new)

    def _bare_backward(self, target: str) -> Dict[str, str]:
        return {r["form"]: r["value"] for r in _load("circumflex_backward.json")[target]}

    @cached_property
    def reform1911_bare_backward(self) -> Dict[str, str]:
        """The words that a backward pass toward reforma_1911 writes without the circumflex
        (tôda -> toda), from ``data/circumflex_backward.json``. Each row quotes its counts."""
        return self._bare_backward("reforma_1911")

    @cached_property
    def etymological_bare_backward(self) -> Dict[str, str]:
        """The words that a backward pass toward etymological writes without the circumflex
        (êste -> este), from ``data/circumflex_backward.json``."""
        return self._bare_backward("etymological")

    def _from_1911(self, target: str) -> Dict[str, str]:
        return {r["form"]: r["value"] for r in self._spelling
                if r["era"] == "reforma_1911" and r["target"] == target}

    @cached_property
    def reform1911_to_1945(self) -> Dict[str, str]:
        """The 1911 -> pt_1945 rows of the spelling table, for the words that no rule of
        the edge reaches (quási -> quase)."""
        return self._from_1911("pt_1945")

    @cached_property
    def reform1911_to_1943(self) -> Dict[str, str]:
        """The 1911 -> br_1943 rows of the spelling table (quási -> quase)."""
        return self._from_1911("br_1943")

    def _back_to_1911(self, target: str) -> Dict[str, str]:
        return {r["value"]: r["form"] for r in self._spelling
                if r["era"] == "reforma_1911" and r["target"] == target and r["curated"]}

    @cached_property
    def reform1911_from_1945(self) -> Dict[str, str]:
        """The curated 1911 -> pt_1945 rows, inverted: the backward pass of the edge reads
        them (cena -> scena)."""
        return self._back_to_1911("pt_1945")

    @cached_property
    def reform1911_from_1943(self) -> Dict[str, str]:
        """The curated 1911 -> br_1943 rows, inverted (cena -> scena)."""
        return self._back_to_1911("br_1943")

    # --------------------------------------------------- 1971/73 differential
    @cached_property
    def accent_71_73_old2new(self) -> Dict[str, str]:
        """The differential circumflex that 1971 drops: the rows of ``differential``, of
        ``forward_only`` and of ``vocabulary_1943``. The backward pass reads
        :attr:`accent_71_73_new2old`."""
        bare = str.maketrans("êô", "eo")
        rows = {**self._accent_71_73["differential"], **self._accent_71_73["forward_only"],
                **{form: form.translate(bare)
                   for row in self._accent_71_73["vocabulary_1943"] for form in row["forms"]}}
        return {k.lower(): v.lower() for k, v in rows.items()}

    @cached_property
    def accent_71_73_new2old(self) -> Dict[str, str]:
        """The ``differential`` rows inverted. A ``forward_only`` or a
        ``vocabulary_1943`` row has no inverse (corte, deveras, fora, gosto)."""
        return _invert({k.lower(): v.lower() for k, v in self._accent_71_73["differential"].items()})


def _clean_ao_map(cells: Dict[str, List[str]]) -> Dict[str, str]:
    """Lowercase an AO1990 map and keep the first form of each cell."""
    out: Dict[str, str] = {}
    for k, v in cells.items():
        if not v:
            continue
        kl, vl = k.lower().strip(), v[0].lower().strip()
        # A capitalisation-only change (Janeiro -> janeiro) is no row: casefolded, it
        # would mark the modern word as pre-AO1990.
        if kl and kl != vl:
            out[kl] = vl
    return out


def _dual_full(cells: Dict[str, List[str]],
               homographs: FrozenSet[str] = frozenset()) -> Dict[str, str]:
    """The form without the consonant -> the form with it, for each dual cell (a row
    with two AO1990 forms) of an AO1990 map, and for the regular plurals of both."""
    out: Dict[str, str] = {}
    for forms in cells.values():
        cell = {f.lower().strip() for f in forms if f and f.strip()}
        if len(cell) != 2:
            continue
        bare, full = sorted(cell, key=len)
        if bare in homographs:
            continue
        out[bare] = full
        plurals = _plural(bare), _plural(full)
        if None not in plurals:
            out[plurals[0]] = plurals[1]
    return out


def _plural(word: str) -> Optional[str]:
    """The plural of a dual cell form, for the endings the cells of the AO1990 maps
    have: a word in -a, -e or -o takes -s, and -or and -z take -es; carácter and
    caráter make caracteres and carateres (Base IV 1º c names that pair), and the
    adjectives dactilar and datilar take -es (Aulete, datilar: "adj. || dactilar"); -ção makes
    -ções; -al makes -ais; -vel and the unstressed -il of táctil make -eis (Priberam,
    táctil: "Plural: táteis. Plural: tácteis"); a compound of região makes -regiões
    (Priberam, eurorregional: "reúne regiões"). ``None`` for any other form: the
    verbs and the adverbs in -mente."""
    if word in ("carácter", "caráter"):
        return deaccent(word) + "es"
    if word in ("dactilar", "datilar"):
        return word + "es"
    if word.endswith("ção"):
        return word[:-3] + "ções"
    if word.endswith("região"):
        return word[:-2] + "ões"
    if word.endswith(("a", "e", "o")) and not word.endswith(("ão", "mente")):
        return word + "s"
    if word.endswith(("or", "z")):
        return word + "es"
    if word.endswith("al"):
        return word[:-2] + "ais"
    if word.endswith(("vel", "til")):
        return word[:-2] + "eis"
    return None


def _joined(word: str) -> Tuple[str, str]:
    """``word`` joined as written, and joined with the r or s after a hyphen doubled."""
    return word.replace("-", ""), word.replace("-r", "rr").replace("-s", "ss").replace("-", "")


def _with_plurals(rows: Dict[str, str]) -> Dict[str, str]:
    """``rows`` and the plural (``_plural``) of each row that only joins a hyphenated
    compound or drops an accent (pára-quedista -> paraquedista, pêra -> pera). A join
    may double the r or s of the second element (euro-região -> eurorregião, AO1990
    Base XVI 2.º a). A row that drops a consonant is left out: a dual spelling is valid
    in the other variety, and the dual cells decide its plural. A locution (fim de semana) is left out too."""
    out = dict(rows)
    for old, new in rows.items():
        plural = _plural(old), _plural(new)
        if (None not in plural and old != new
                and deaccent(new).replace("-", "") in _joined(deaccent(old))):
            out.setdefault(*plural)
    return out


def _invert(mapping: Dict[str, str]) -> Dict[str, str]:
    """Invert a 1:1-ish map; on collision the first key seen wins (stable)."""
    out: Dict[str, str] = {}
    for k, v in mapping.items():
        out.setdefault(v, k)
    return out


# a process-wide shared instance (the data files are read-only)
_SHARED: Optional[Lexicon] = None


def get_lexicon() -> Lexicon:
    global _SHARED
    if _SHARED is None:
        _SHARED = Lexicon()
    return _SHARED
