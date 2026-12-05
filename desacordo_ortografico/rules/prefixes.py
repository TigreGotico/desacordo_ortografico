"""The prefix joins of the Brazilian norm of 1943 and of AO1990."""
from __future__ import annotations

from ..lexicon import deaccent
from .reform_1911 import is_foreign_spelling
from .tokens import _VOWELS

# euro- is not in the list. In euro-africano it is europeu reduced, the first element of a
# compound of two adjectives, and AO1990 Base XV 1 writes those with the hyphen: "Emprega-se
# o hífen nas palavras compostas por justaposição que não contêm formas de ligação e cujos
# elementos, de natureza nominal, adjetival, numeral ou verbal, constituem uma unidade
# sintagmática e semântica e mantêm acento próprio, podendo dar-se o caso de o primeiro
# elemento estar reduzido: ano-luz, arcebispo-bispo, arco-íris, decreto-lei, és-sueste,
# médico-cirurgião, rainha-cláudia, tenente-coronel, tio-avô, turma-piloto; alcaide-mor,
# amor-perfeito, guarda-noturno, mato-grossense, norte-americano, porto-alegrense,
# sul-africano; afro-asiático, afro-luso-brasileiro, azul-escuro, luso-brasileiro,
# primeiro-ministro, primeiro-sargento, primo-infeção, segunda-feira; conta-gotas,
# finca-pé, guarda-chuva." The ABL VOLP and the VOP write euro-africano, euro-americano,
# euro-árabe, euro-asiático, euro-atlântico and euro-siberiano.
_RS_PREFIXES = {
    "ante", "anti", "arqui", "auto", "co", "contra", "eletro", "electro", "extra",
    "hidro", "infra", "intra", "macro", "micro", "mini", "multi", "neo",
    "pluri", "proto", "pseudo", "retro", "semi", "sobre", "supra", "ultra",
    "geo", "tele", "agro", "aero", "foto", "psico", "socio",
}


# The prefixes of _RS_PREFIXES that the 1943 Formulário, 46 5.º, does not list. 46 3.º
# Observação keeps euro- hyphenated (euro-africano), and the Pequeno Vocabulário of 1943
# writes co- with the hyphen (co-administrador, co-arrendador, co-diretor).
_UNLISTED_1943 = _RS_PREFIXES - {
    "auto", "contra", "extra", "infra", "intra", "neo", "proto", "pseudo", "semi", "ultra",
    "ante", "anti", "arqui", "sobre", "supra", "euro", "co",
}


def br_1943_prefix_join(word: str) -> str:
    """Join a prefix that the 1943 Formulário does not list to a second element that
    starts with r or s, and double the consonant (micro-sistema -> microssistema).

    The Formulário Ortográfico of 1943 (Academia Brasileira de Letras), 45: "Só se ligam
    por hífen os elementos das palavras compostas em que se mantém a noção da composição,
    isto é, os elementos das palavras compostas que mantêm a sua independência fonética,
    conservando cada um a sua própria acentuação, porém formando o conjunto perfeita
    unidade de sentido." 46 lists the cases of the hyphen, and its 5.º names the prefixes:
    auto, contra, extra, infra, intra, neo, proto, pseudo, semi and ultra (a), ante, anti,
    arqui and sôbre (b), supra (c), and super, ab, ad, ob, sob, sub, pan, mal, bem, sem,
    sota, soto, vice, vizo, ex, pós, pré and pró (d to i). 22: "Duplicam-se
    o r e o s todas as vezes que a um elemento de composição terminado em vogal se segue,
    sem interposição do hífen, palavra começada por uma daquelas letras: albirrosado,
    arritmia, altíssono, derrogar, prerrogativa, pressentir, ressentimento, sacrossanto,
    etc." The Pequeno Vocabulário of 1943 writes microssismo, microrradiógrafo,
    hidrorragia, macrorrizo, multissecular, plurissecular, geossinclinal, telessismógrafo
    and fotossíntese. Before a vowel or h the word stays as written.
    """
    pre, _, base = word.partition("-")
    if pre not in _UNLISTED_1943 or "-" in base or deaccent(base[:1]) not in ("r", "s"):
        return word
    return ao1990_hyphen_rs(word)


def ao1990_hyphen_rs(word: str, co_drops_h: bool = False) -> str:
    """Join a prefix that ends in a vowel to the second element where AO1990 Base XVI
    writes no hyphen. Restricted to a known prefix list so genuine noun+noun compounds
    (guarda-sol) are untouched.

    - Base XVI 2º a: before r or s the hyphen goes and the consonant doubles
      ('anti-religioso'->'antirreligioso', 'co-seno'->'cosseno'). Portuguese never
      writes rr or ss before a consonant, so it doubles only before a vowel
      ('anti-spam'->'antispam').
    - Base XVI 2º b: before a different vowel the hyphen goes ('auto-estrada'->
      'autoestrada'). Before the same vowel it stays (1º b: 'micro-onda').
    - Base XVI 1º b Obs.: "Nas formações com o prefixo co-, este aglutina-se em geral
      com o segundo elemento mesmo quando iniciado por o: coobrigação, coocupante,
      coordenar, cooperação, cooperar, etc." So co- joins before o too.
    - Base XVI 1: "só se emprega o hífen nos seguintes casos", so co- joins before a
      consonant ('co-fatores'->'cofatores'). The other prefixes keep the hyphen there.
    - Base XVI 1º a keeps the hyphen before h ('co-herdeiro'). With ``co_drops_h`` co-
      joins there too and the h goes ('co-herdeiro'->'coerdeiro'), as the ABL VOLP writes.

    A loanword keeps its hyphen ('co-working'), as the VOLP writes it, and so does a
    second element that does not start with a letter ('co-1').
    """
    pre, hyphen, base = word.partition("-")
    if not hyphen or "-" in base:
        return word
    if pre not in _RS_PREFIXES or not base[:1].isalpha() or is_foreign_spelling(word):
        return word
    first = deaccent(base[0])
    if first in ("r", "s"):
        doubled = base[0] if base[1:2] and base[1] in _VOWELS else ""
        return pre + doubled + base
    if first in "aeiou":
        return pre + base if pre == "co" or first != pre[-1] else word
    if pre == "co":
        if first == "h":
            return pre + base[1:] if co_drops_h else word
        return pre + base
    return word
