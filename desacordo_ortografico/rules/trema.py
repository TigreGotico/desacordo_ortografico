"""The trema: the hiatus trema of 1943 and 1971, and the AO1990 drop."""
from __future__ import annotations

import re

from .tokens import per_segment


# Portuguese writes the trema only after g or q (frequência, linguiça) and on a hiatus
# (saüdade, vaïdade). The 1943 Formulário, 43, Obs. 2.ª, allows the hiatus trema: "É
# lícito o emprego do trema quando se quer indicar que um encontro de vogais não forma
# ditongo, mas hiato: saüdade, vaïdade". Lei n.º 5.765 of 1971, Art. 1.º, drops it from an
# unstressed syllable: "fica abolido o trema nos hiatos átonos". The trema after g or q
# stays until AO1990. A stressed ï or ü after a vowel is no Portuguese spelling (the acute
# marks that hiatus: saúde), so the word is foreign and keeps it (Anaïs, naïf).
_HIATUS_TREMA_RE = re.compile(r"(?<=[aeiouáàâãéêíóôõú])[üï]")
_TREMA_BARE = str.maketrans("üï", "ui")
_STRESS_MARK_RE = re.compile("[áâãéêíóôõú]")
_PAROXYTONE_END_RE = re.compile("(?:[aeo]s?|[ae]m|ens)$")
_NUCLEUS_RE = re.compile("[aeiouáàâãéêíóôõúüï]+")


def drop_hiatus_trema(word: str) -> str:
    """ü -> u and ï -> i after a vowel in an unstressed syllable (saüdade -> saudade).

    The stress is on the vowel with an acute, a circumflex or a tilde. A part with none
    has it on the syllable before the last when it ends in a, e, o, as, es, os, am, em or
    ens, and on the last syllable otherwise. The vowel with the trema is a syllable.
    One-way."""
    def drop(part: str) -> str:
        if _STRESS_MARK_RE.search(part):
            return _HIATUS_TREMA_RE.sub(lambda m: m[0].translate(_TREMA_BARE), part)
        after_stress = 1 if _PAROXYTONE_END_RE.search(part) else 0

        def bare(m: "re.Match[str]") -> str:
            stressed = len(_NUCLEUS_RE.findall(part, m.end())) == after_stress
            return m[0] if stressed else m[0].translate(_TREMA_BARE)

        return _HIATUS_TREMA_RE.sub(bare, part)

    return per_segment(word, drop)


# AO1990 Base XIV 1º drops every trema of a Portuguese word. Its Obs. keeps it in
# derivatives of foreign names, where ü follows a consonant other than g or q: "Conserva-se,
# no entanto, o trema, de acordo com a Base I, 3º, em palavras derivadas de nomes próprios
# estrangeiros: hübneriano, de Hübner, mülleriano, de Müller". The Bases Analíticas of the
# Acordo of 1945, 2, keep it too: "mülleriano, de Müller".
_TREMA_RE = re.compile(r"(?<=[gqaeiouáàâãéêíóôõú])ü")


def ao1990_drop_trema(word: str) -> str:
    """ü -> u after g, q or a vowel, and an unstressed ï -> i after a vowel; reversible
    via lexicon only."""
    return _TREMA_RE.sub("u", drop_hiatus_trema(word))
