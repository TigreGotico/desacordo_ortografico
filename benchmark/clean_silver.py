#!/usr/bin/env python3
"""Make each line of the silver corpus internally consistent.

The five cells of a sentence are NOT all orthographic variants of one another: the
European line (etymological, pt_1973, ao1990-pt) and the Brazilian line (br_1971,
ao1990-br) may legitimately differ in *lexis* (ficheiro/arquivo, utilizador/usuário).
So consistency is checked **within each line**, where the cells differ only by the
documented era transforms (which the skeleton folds).

This tool does three things:

1. **Correct AO1990 cells** — force a dual/divergence word to the variant of the
   library's maps in the modern cells (`receptor`->`recetor` in ao1990-pt).
2. **Normalise etymological tokens** — replace an etymological token that neither the
   1911 word map nor the digraph and geminate rules reduce to its pt_1973 token with the
   pt_1973 token (``validate_etym``).
3. **Drop, never fix** — any sentence whose European *or* Brazilian line is internally
   inconsistent (an article slip, a different word, a token-count mismatch) is removed.

The result is a corpus where every line is self-consistent. A wrong form that is the same
in every cell of a line passes the check.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter

from desacordo_ortografico.lexicon import deaccent, get_lexicon
from desacordo_ortografico.rules import reform_1911

HERE = os.path.dirname(os.path.abspath(__file__))
_TOK = re.compile(r"[0-9A-Za-zÀ-ɏ]+(?:[-'][0-9A-Za-zÀ-ɏ]+)*")


def _reassemble(original: str, new_tokens) -> str:
    it = iter(new_tokens)
    return _TOK.sub(lambda m: next(it), original)


def validate_etym(rec, lex) -> int:
    """Replace any hallucinated etymological token with the modern form.

    An etymological token is *sanctioned* only if it is a verified 1911 lexicon entry or
    the deterministic digraph+geminate rules reduce it to the corresponding pt_1973 word.
    Anything else (an invented cluster like ``reconstrucção``, or a stray accent on a
    non-etymological word) is normalised to the pt_1973 token. Accent-only differences are
    likewise normalised to pt_1973, since pre-1911 accentuation was not systematic."""
    et = _TOK.findall(rec["cells"]["etymological"])
    pt = _TOK.findall(rec["cells"]["pt_1973"])
    if len(et) != len(pt):
        return 0
    new, n = [], 0
    for a, b in zip(et, pt):
        al, bl = a.lower(), b.lower()
        if al == bl:
            new.append(a)
        elif deaccent(al) == deaccent(bl):
            new.append(_capitalise(bl, a))   # accent-only slip -> use pt_1973
            n += 1
        elif (lex.reform1911_old2new.get(al) == bl
              or reform_1911.reform_1911_geminates(reform_1911.reform_1911_digraphs(al), lex.wordset) == bl):
            new.append(a)                    # sanctioned etymological form
        else:
            new.append(_capitalise(bl, a))   # hallucination -> use pt_1973
            n += 1
    rec["cells"]["etymological"] = _reassemble(rec["cells"]["etymological"], new)
    return n


def skel(tok: str) -> str:
    """Fold a token to an orthography-invariant skeleton (aggressive on purpose)."""
    t = re.sub(r"[-'’]", "", tok.lower())
    t = deaccent(t)
    t = re.sub(r"^e(?=s[bcdfgpqt])", "", t)   # prothetic e: esfera<->sphera, estilo<->stylo
    t = t.replace("ph", "f").replace("th", "t").replace("rh", "r")
    t = t.replace("ch", "c").replace("qu", "c").replace("k", "c").replace("q", "c")
    t = t.replace("sc", "c").replace("y", "i")  # sciencia<->ciência
    t = t.replace("mp", "n")                     # assumpção<->assunção, peremptório<->perentório
    for p, r in (("cç", "ç"), ("ct", "t"), ("pç", "ç"), ("pt", "t"), ("pc", "c")):
        t = t.replace(p, r)
    t = t.replace("ü", "u").replace("mn", "n").replace("ps", "s")
    t = t.replace("mf", "nf").replace("str", "st").replace("ç", "c")  # triumpho<->triunfo
    t = re.sub(r"(.)\1+", r"\1", t)
    return t.lstrip("h")


def _capitalise(form: str, like: str) -> str:
    return form[:1].upper() + form[1:] if like[:1].isupper() else form


def correct_ao90(rec, lex) -> int:
    """Pass 1: force dual/divergence words to the right variant in the modern cells."""
    n = 0
    plan = [("ao1990-pt", lex.dual_br2pt, lex.divergence_br2pt),
            ("ao1990-br", lex.dual_pt2br, lex.divergence_pt2br)]
    for norm, dmap, vmap in plan:
        def repl(m, dmap=dmap, vmap=vmap):
            nonlocal n
            w = m.group(0)
            fix = dmap.get(w.lower()) or vmap.get(w.lower())
            if fix:
                n += 1
                return _capitalise(fix, w)
            return w
        rec["cells"][norm] = _TOK.sub(repl, rec["cells"][norm])
    return n


def cells_consistent(rec, cells) -> bool:
    """Rigorous: every cell's tokens fold to the same skeleton at each position."""
    toks = [_TOK.findall(rec["cells"][nm]) for nm in cells]
    if len({len(t) for t in toks}) != 1:
        return False
    for pos in range(len(toks[0])):
        if len({skel(toks[i][pos]) for i in range(len(cells))}) != 1:
            return False
    return True


def etym_ok(rec) -> bool:
    """The etymological cell is harder to fold (open-ended transforms), so it is only
    rejected for a *short-word* mismatch (an article slip) or a clearly *different word*
    (skeletons sharing no 3-letter prefix). Long unfolded transforms (electron/eletrão,
    symptoma/sintoma, -aes/-ais) are tolerated."""
    et = _TOK.findall(rec["cells"]["etymological"])
    pt = _TOK.findall(rec["cells"]["pt_1973"])
    if len(et) != len(pt):
        return False
    for a, b in zip(et, pt):
        sa, sb = skel(a), skel(b)
        if sa != sb and (max(len(a), len(b)) <= 3 or sa[:3] != sb[:3]):
            return False
    return True


def main():
    lex = get_lexicon()
    corpus = [json.loads(line) for line in open(os.path.join(HERE, "silver_corpus.jsonl"),
                                                encoding="utf-8") if line.strip()]
    out = []
    stats = Counter()
    for rec in corpus:
        stats["ao90_variant_fixes"] += correct_ao90(rec, lex)
        stats["etym_hallucination_fixes"] += validate_etym(rec, lex)
        if (cells_consistent(rec, ["pt_1973", "ao1990-pt"])
                and cells_consistent(rec, ["br_1971", "ao1990-br"])
                and etym_ok(rec)):
            out.append(rec)
        else:
            stats["dropped"] += 1

    with open(os.path.join(HERE, "silver_corpus.jsonl"), "w", encoding="utf-8") as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"input sentences:           {len(corpus)}")
    print(f"AO1990 variant fixes:      {stats['ao90_variant_fixes']}")
    print(f"dropped (line-inconsistent):{stats['dropped']}")
    print(f"clean corpus:              {len(out)} sentences ({len(out) * 5} renderings)")


if __name__ == "__main__":
    main()
