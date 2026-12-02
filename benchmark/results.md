# desacordo_ortografico benchmark

Corpus: `silver_corpus.jsonl` — 1329 parallel sentences (6645 renderings across 5 norms).

## Conversion

| pair | exact-match | token agreement |
|------|-------------|-----------------|
| etymological->pt_1973 | 1325/1329 = 99.7% | 100.0% |
| etymological->ao1990-pt | 1314/1329 = 98.9% | 99.9% |
| etymological->ao1990-br | 1211/1329 = 91.1% | 98.4% |
| pt_1973->ao1990-pt | 1318/1329 = 99.2% | 99.9% |
| br_1971->ao1990-br | 1324/1329 = 99.6% | 100.0% |
| ao1990-pt->ao1990-br | 1208/1329 = 90.9% | 98.4% |
| ao1990-br->ao1990-pt | 1213/1329 = 91.3% | 98.5% |

**Overall: 95.8% exact-match, 99.3% token agreement over 9303 conversions.**

### Conversion agreement by feature family

| feature | exact-match | n |
|---------|-------------|---|
| hyphen_rs | 84.4% | 385 |
| silent_pt | 93.9% | 378 |
| divergence | 94.4% | 2058 |
| months | 94.7% | 357 |
| silent_ct | 94.8% | 2688 |
| dual | 95.7% | 1358 |
| nasal | 96.2% | 3605 |
| differential | 96.5% | 511 |
| digraph | 96.9% | 2023 |
| ch_k | 97.9% | 567 |
| diphthong | 97.9% | 1015 |
| geminate | 98.1% | 1610 |
| trema | 98.5% | 819 |
| mn_ps | 100.0% | 336 |

## Detection

**Compatible agreement: 95.4%** over 6645 renderings.

Confusion (nominal norm -> predicted, raw counts; off-diagonal often reflects norms that are spelling-identical for a given sentence):

| nominal \ predicted | ao1990 | ao1990-br | ao1990-pt | br_1971 | etymological | pt_1973 |
|---|---|---|---|---|---|---|
| etymological | 226 | 0 | 246 | 0 | 403 | 454 |
| pt_1973 | 462 | 0 | 319 | 0 | 1 | 547 |
| ao1990-pt | 804 | 1 | 524 | 0 | 0 | 0 |
| br_1971 | 555 | 397 | 15 | 224 | 0 | 138 |
| ao1990-br | 808 | 459 | 14 | 0 | 0 | 48 |

## Sister-language guard

**Accuracy: 93.3%** over 15 samples.

## Summary

- conversion exact-match: **95.8%**
- conversion token agreement: **99.3%**
- detection compatible agreement: **95.4%**
- guard accuracy: **93.3%**
