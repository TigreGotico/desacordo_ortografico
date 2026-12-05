"""The AO1990 accent drops.

AO1990 drops the acute of the open diphthongs éi and ói in paroxytones only. Base IX 3º:
"Não se acentuam graficamente os ditongos representados por ei e oi da sílaba
tónica/tônica das palavras paroxítonas [...]: assembleia, boleia, ideia, [...] heroico,
introito, jiboia, moina, paranoico, zoina." Base XI 1º keeps it in proparoxytones, real
and apparent: "a) As palavras proparoxítonas que apresentam na sílaba tónica/tônica as
vogais abertas grafadas a, e, o e ainda i, u ou ditongo oral começado por vogal aberta"
and "b) As chamadas proparoxítonas aparentes, [...] que terminam por sequências vocálicas
pós-tónicas/pós-tônicas praticamente consideradas como ditongos crescentes (-ea, -eo,
-ia, -ie, -io, -oa, -ua, -uo, etc.)". So the accent goes only when one syllable follows
the diphthong, and a final -ea, -eo, -ia, -ie, -io, -oa, -ua or -uo counts as two:
alantóideo (a-lan-tói-de-o) and einstéinio keep it. Each part of a hyphenated word has
its own stress, Base XV 1º: "cujos elementos [...] constituem uma unidade sintagmática e
semântica e mantêm acento próprio". The oxytone parts of rói-rói and
ascídia-de-anéis-brancos keep their accent. Base IX 2º a) gives the acute before -l, -n,
-r, -x and -ps to "as vogais abertas grafadas a, e, o e ainda i ou u" and names no
diphthong. The vocabularies keep the accent on the diphthong of a paroxytone in -r: the ABL
VOLP lists "destróier s.m." and "gêiser s.m." (a search for "géiser" returns it), and the
ABL Pequeno Vocabulário of 1943 lists "destróier, s. m.: adapt. do ingl. destroyer" (scan
page 522). So a paroxytone in -l, -n, -r, -x or -ps keeps the accent of its diphthong.
"""
from __future__ import annotations

import re

from .tokens import _VOWELS, per_segment


def drop_differential(word: str, dmap: dict) -> str:
    """Drop an AO1990 differential accent, reaching inside a hyphenated compound too
    (``busca-pólos`` -> ``busca-polos``, ``pára-choques`` -> ``para-choques``). Only the
    accented differential forms are keys, so splitting never touches an unrelated part."""
    if word in dmap:
        return dmap[word]
    if "-" in word:
        return "-".join(dmap.get(p, p) for p in word.split("-"))
    return word


def ao1990_drop_accents(word: str) -> str:
    """Drop the AO1990-abolished accents that follow a regular pattern.

    * open diphthong éi/ói in **paroxytones** (idéia->ideia, heróico->heroico) — but
      NOT oxytones (herói, anéis, papéis, faróis) or proparoxytones (alantóideo,
      einstéinio), which keep theirs;
    * circumflex on the hiatus ôo (vôo->voo, enjôo->enjoo);
    * circumflex on the 3rd-person-plural -êem (lêem->leem, vêem->veem).

    One-way: eia/oi/oo also occur in words that never had an accent (meia).
    """
    return ao1990_drop_hiatus_accent(ao1990_drop_diphthong_accent(word))


_RE_OPEN_DIPHTHONG = re.compile("([éó])i")
# Base IX 2º a) endings: the paroxytone keeps the accent of its diphthong.
_RE_IX_2A_END = re.compile("(?:[lnrx]|ps)$", re.IGNORECASE)
_RE_VOWEL_RUN = re.compile("[%s]+" % _VOWELS)
# the post-tonic endings that Base XI 1º b) reads as two syllables
_RE_RISING_END = re.compile("(?:ea|eo|ia|ie|io|oa|ua|uo)s?$")


def ao1990_drop_diphthong_accent(word: str) -> str:
    """éi/ói -> ei/oi when exactly one syllable follows in its part of the word
    (idéia->ideia, jibóias->jiboias). Oxytones (herói, rói-rói) and proparoxytones
    (alantóideo, einstéinio) keep it."""
    def drop(part: str) -> str:
        def bare(m: re.Match) -> str:
            tail = part[m.end():]
            if (len(_RE_VOWEL_RUN.findall(tail)) != 1 or _RE_RISING_END.search(tail)
                    or _RE_IX_2A_END.search(tail)):
                return m.group(0)
            return {"é": "e", "ó": "o"}[m.group(1)] + "i"

        return _RE_OPEN_DIPHTHONG.sub(bare, part)

    return per_segment(word, drop)


def ao1990_drop_hiatus_accent(word: str) -> str:
    """ôo -> oo (vôo->voo) and 3rd-person-plural êem -> eem (lêem->leem)."""
    return word.replace("ôo", "oo").replace("êem", "eem")


# AO1990 Base X 7º: the rhizotonic forms of arguir, redarguir and the verbs of the type of
# averiguar "prescindem do acento agudo na vogal tónica/tônica grafada u" (arguem,
# averigue, enxague). The stressed u stands between g or q and e or i.
_GU_QU_ACUTE_RE = re.compile(r"(?<=[gq])ú(?=[ei])")


def ao1990_drop_gu_qu_acute(word: str) -> str:
    """gúe/qúe/gúi -> gue/que/gui (averigúe->averigue, argúi->argui)."""
    return _GU_QU_ACUTE_RE.sub("u", word)
