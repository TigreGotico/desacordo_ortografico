# Portal Novo Acordo benchmark

<!-- agent-hint
covers: the scores of convert() on the ILTEC Portal «Novo Acordo» word lists
source: `benchmark/portal_novoacordo.py`, `benchmark/results_portal.json`
generated: yes, by `benchmark/portal_novoacordo.py`; do not edit by hand
verify: python benchmark/portal_novoacordo.py && git diff --stat -- benchmark/results_portal.json docs/portal_benchmark.md
see: `data.md`, `../benchmark/README.md`
-->

The data is the dataset [TigreGotico/portal-novo-acordo-ortografico](https://huggingface.co/datasets/TigreGotico/portal-novo-acordo-ortografico) at revision `d6851ce399b0b828540d316a8bc46fc25afbd2d5`. It holds the «Novo Acordo» lists of the Portal da Língua Portuguesa (ILTEC), «de livre acesso» (© ILTEC).

A forward case converts each old form and accepts any form of `nova`. A backward case runs only on rows where `nova` has one form, and accepts any old form. The verb rows are the forms whose spelling changes while the citation form does not.

| Direction | Cases | Correct | Accuracy |
|---|---:|---:|---:|
| `pt_1973->ao1990-pt` | 9,833 | 9,715 | 98.80% |
| `br_1971->ao1990-br` | 10,023 | 9,915 | 98.92% |
| `ao1990-pt->pt_1973` | 5,652 | 4,916 | 86.98% |
| `ao1990-br->br_1971` | 4,685 | 3,940 | 84.10% |
| `verbs pt_1973->ao1990-pt` | 94 | 46 | 48.94% |
| `verbs ao1990-pt->pt_1973` | 94 | 2 | 2.13% |
| `verbs br_1971->ao1990-br` | 94 | 46 | 48.94% |
| `verbs ao1990-br->br_1971` | 94 | 3 | 3.19% |

`benchmark/results_portal.json` lists the first 20 misses of each direction.

---
[← Sources](sources.md) · [Home](index.md) · [Vocabulary conversion →](vocabulary.md)
