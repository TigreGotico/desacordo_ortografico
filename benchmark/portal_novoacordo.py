#!/usr/bin/env python3
"""Score ``convert()`` on the ILTEC Portal «Novo Acordo» lists.

The data is the Hugging Face dataset TigreGotico/portal-novo-acordo-ortografico at
the pinned revision. Writes ``results_portal.json`` and ``docs/portal_benchmark.md``.

    python benchmark/portal_novoacordo.py [--data-dir DIR]

Without ``--data-dir`` the script downloads the pinned revision with the optional
``huggingface_hub`` package.
"""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter

from desacordo_ortografico import convert

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ID = "TigreGotico/portal-novo-acordo-ortografico"
REVISION = "d6851ce399b0b828540d316a8bc46fc25afbd2d5"
FILES = ("data/words.jsonl", "data/verb_forms.jsonl")
DOC = os.path.join(HERE, "..", "docs", "portal_benchmark.md")
OUT = os.path.join(HERE, "results_portal.json")


def variants(cell):
    """The forms of one old-spelling cell (the Portal separates them with commas)."""
    return [v.strip() for v in re.split(r"\s*,\s*", cell)] if cell else []


def word_cases(row):
    """Yield ``(direction, source, target, text, gold_forms)`` for one words row.

    A forward case converts each old form and accepts any form of ``nova``. A
    backward case runs only when ``nova`` has one form, and accepts any old form.
    """
    for old_col, old_norm, new_norm in (("antiga_pt_1945", "pt_1973", "ao1990-pt"),
                                        ("antiga_br_1943", "br_1971", "ao1990-br")):
        old = variants(row[old_col])
        if not old:
            continue
        for form in old:
            yield f"{old_norm}->{new_norm}", old_norm, new_norm, form, row["nova"]
        if len(row["nova"]) == 1:
            yield f"{new_norm}->{old_norm}", new_norm, old_norm, row["nova"][0], old


def verb_cases(row):
    old, new = row["forma_antiga"], row["forma_nova"]
    for old_norm, new_norm in (("pt_1973", "ao1990-pt"), ("br_1971", "ao1990-br")):
        yield f"verbs {old_norm}->{new_norm}", old_norm, new_norm, old, [new]
        yield f"verbs {new_norm}->{old_norm}", new_norm, old_norm, new, [old]


def load(data_dir):
    if data_dir is None:
        try:
            from huggingface_hub import snapshot_download
        except ImportError:
            raise SystemExit("install huggingface_hub, or pass --data-dir with a local copy")
        data_dir = snapshot_download(REPO_ID, repo_type="dataset", revision=REVISION,
                                     allow_patterns=list(FILES))
    out = []
    for name in FILES:
        with open(os.path.join(data_dir, name), encoding="utf-8") as f:
            out.append([json.loads(line) for line in f if line.strip()])
    return out


def score(cases):
    total, correct, misses = Counter(), Counter(), {}
    for direction, src, dst, text, gold in cases:
        got = convert(text, src, dst)
        total[direction] += 1
        if got in gold:
            correct[direction] += 1
        else:
            misses.setdefault(direction, []).append({"input": text, "output": got, "gold": gold})
    return {d: {"cases": total[d], "correct": correct[d],
                "accuracy": round(correct[d] / total[d], 4),
                "first_misses": misses.get(d, [])[:20]} for d in total}


def write_doc(results):
    lines = [
        "# Portal Novo Acordo benchmark",
        "",
        "<!-- agent-hint",
        "covers: the scores of convert() on the ILTEC Portal «Novo Acordo» word lists",
        "source: `benchmark/portal_novoacordo.py`, `benchmark/results_portal.json`",
        "generated: yes, by `benchmark/portal_novoacordo.py`; do not edit by hand",
        "verify: python benchmark/portal_novoacordo.py && git diff --stat -- benchmark/results_portal.json docs/portal_benchmark.md",
        "see: `data.md`, `../benchmark/README.md`",
        "-->",
        "",
        f"The data is the dataset [{REPO_ID}](https://huggingface.co/datasets/{REPO_ID}) "
        f"at revision `{REVISION}`. It holds the «Novo Acordo» lists of the Portal da "
        "Língua Portuguesa (ILTEC), «de livre acesso» (© ILTEC).",
        "",
        "A forward case converts each old form and accepts any form of `nova`. A backward "
        "case runs only on rows where `nova` has one form, and accepts any old form. The "
        "verb rows are the forms whose spelling changes while the citation form does not.",
        "",
        "| Direction | Cases | Correct | Accuracy |",
        "|---|---:|---:|---:|",
    ]
    for d, r in results["directions"].items():
        lines.append(f"| `{d}` | {r['cases']:,} | {r['correct']:,} | {r['accuracy']:.2%} |")
    lines += ["", "`benchmark/results_portal.json` lists the first 20 misses of each direction.",
              "", "---", "[← Sources](sources.md) · [Home](index.md)", ""]
    with open(DOC, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-dir", help="a local copy of the dataset at the pinned revision")
    args = ap.parse_args()
    words, verbs = load(args.data_dir)
    cases = [c for row in words for c in word_cases(row)] + [c for row in verbs for c in verb_cases(row)]
    print(f"rows in: {len(words)} words, {len(verbs)} verb forms; cases out: {len(cases)}")
    results = {"dataset": REPO_ID, "revision": REVISION,
               "source": "ILTEC Portal da Língua Portuguesa, Novo Acordo lists (livre acesso, © ILTEC)",
               "directions": score(cases)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
        f.write("\n")
    write_doc(results)
    for d, r in results["directions"].items():
        print(f"{d:32} {r['correct']:>6}/{r['cases']:<6} {r['accuracy']:.2%}")


if __name__ == "__main__":
    main()
