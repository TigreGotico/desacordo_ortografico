"""Reforma de 1911: the Greek digraphs, the foreign spellings and the geminates.
"""
from __future__ import annotations

import re


#: ⟨ch⟩ of [k] in words of Greek origin. Formulário Ortográfico of 1911, VI, drops the h
#: of these groups and writes ⟨c⟩ or ⟨qu⟩: "escrever-se há teatro, retórica, aderir,
#: aborrecer, sirgo, sorgo, caridade, cristão, Cristo, monarca, técnica, cloro, etc. O
#: grupo ch, com o valor de k antes de e, i, será substituito por qu". In these words
#: ⟨ch⟩ before ⟨r⟩, ⟨l⟩, ⟨n⟩ or ⟨th⟩ is [k] and becomes ⟨c⟩: christianismo, chloro,
#: technica, ichthyologia. ⟨ch⟩ before other consonants and after ⟨s⟩ is left alone,
#: because loanwords and names use it for other sounds (sandwichs, Utrecht, Richmond,
#: Schmidt). Before a vowel the word map decides. Names that match still change, as
#: they do under ph, th and y: Christina gives Cristina.
_CH_K_RE = re.compile(r"(?<!s)ch(?=[rln]|th)")


def reform_1911_digraphs(word: str) -> str:
    """ch->c before r, l, n or th, then ph->f, th->t, rh->r, y->i. One-way: the inverse
    is ambiguous."""
    word = _CH_K_RE.sub("c", word)
    word = word.replace("ph", "f").replace("th", "t").replace("rh", "r")
    word = word.replace("y", "i")
    return word


# The 1911 Formulário reforms the spelling of "todas as palavras portuguesas, ou
# aportuguesadas": I proscribes k, w and y in them, and II writes them "sómente com umas
# ou com outras" of its letters. A loanword or a foreign name is neither, so the 1911
# rule fallbacks leave it alone. Its derivatives keep its letters too: Formulário I,
# Exceção 1.ª, "Poderão usar-se essas letras em vocábulos derivados de nomes próprios
# estrangeiros"; the Bases Analíticas of the Acordo of 1945, 1, "byroniano, taylorista",
# and 2, "quaisquer combinações gráficas não peculiares à nossa escrita".
# A word carries the spelling of a loanword or a foreign name when it has k or w, zz,
# sh, y before a vowel at the start, a final pair of consonants other than ch, ph, th
# and cc (Clifford, Scott, Through), or a ü that follows neither g, q nor a vowel
# (mülleriano, of Müller; Portuguese writes ü only after g or q or on a hiatus). These
# are no such spelling:
# - a single final consonant: AO1990 Base I 5º keeps it in names of the biblical
#   tradition ("Jacob, Job, Moab, Isaac, David, Gad; Gog, Magog; Bensabat, Josafat"),
#   and an abbreviation ends in one (Typ., Rhet.);
# - the final digraphs ch, ph and th: Base I 4º, "Baruch, Loth, Moloch, Ziph" (Math.,
#   Orth.); and final cc, which pre-1911 Portuguese writes in Occ. (occidental);
# - final -ie: Portuguese writes it (espécie, série, anuncie);
# - a y inside or at the end of a word: pre-1911 Portuguese writes it (Bayão, Moreyra,
#   Jayme, Piauhy), and no spelling tells taylorista or byroniano from Baylão or Froylas.
_FOREIGN_RE = re.compile(
    r"[kw]|zz|sh|^y[aeiou]"
    r"|(?!cc$|[cpt]h$)[^aeiouáàâãéêíóôõúüy][^aeiouáàâãéêíóôõúüylrszmnx]$"
    r"|(?<![gqaeiouáàâãéêíóôõú])ü")


def is_foreign_spelling(word: str) -> bool:
    """True when ``word`` carries a letter or cluster of a loanword or foreign name."""
    return bool(_FOREIGN_RE.search(word))


_GEMINATE_RE = re.compile(r"([bcdfgjlmnpqtvz])\1")


def reform_1911_geminates(word: str, wordset=None, kept=()) -> str:
    """Reduce a doubled consonant to a single one, the way 1911 did.

    Etymological geminates (anno, commando, collectiva, sufficiente) collapse, but the
    etymological ``rr``/``ss`` survive in modern spelling (carro, passo) and are excluded
    from the character class. ``mm``/``nn`` also survive in a few modern PT words
    (connosco, comummente), so when a word list is supplied a word already in it is left
    untouched. Applied as a rule fallback so inflections the lexicon omits are handled.
    A word in ``kept`` is a 1945 form and stays: the 1945 Acordo (Base VI 3.º) keeps the
    mute c of ``cc`` after a, e, o (accionista, coleccionar, seccionar), so the pre-AO1990
    forms of the AO1990 map are passed here. One-way.
    """
    if word in kept or (wordset is not None and word in wordset):
        return word
    return _GEMINATE_RE.sub(r"\1", word)
