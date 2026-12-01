# desacordo_ortografico benchmark

Corpus: `silver_corpus.jsonl` — 1329 parallel sentences (6645 renderings across 5 norms).

## Conversion

| pair | exact-match | token-acc |
|------|-------------|-----------|
| etymological->pt_1973 | 1323/1329 = 99.5% | 100.0% |
| etymological->ao1990-pt | 1302/1329 = 98.0% | 99.8% |
| etymological->ao1990-br | 1004/1329 = 75.5% | 96.7% |
| pt_1973->ao1990-pt | 1306/1329 = 98.3% | 99.8% |
| br_1971->ao1990-br | 1324/1329 = 99.6% | 100.0% |
| ao1990-pt->ao1990-br | 1019/1329 = 76.7% | 96.9% |
| ao1990-br->ao1990-pt | 1206/1329 = 90.7% | 98.4% |

**Overall: 91.2% exact-match, 98.8% token-accuracy over 9303 conversions.**

### Conversion accuracy by feature family

| feature | exact-match | n |
|---------|-------------|---|
| dual | 74.4% | 1358 |
| silent_pt | 81.5% | 378 |
| hyphen_rs | 82.6% | 385 |
| differential | 88.6% | 511 |
| silent_ct | 89.0% | 2688 |
| divergence | 89.3% | 2058 |
| months | 90.5% | 357 |
| nasal | 91.4% | 3605 |
| trema | 94.7% | 819 |
| digraph | 95.6% | 2023 |
| geminate | 95.6% | 1610 |
| diphthong | 96.9% | 1015 |
| ch_k | 97.7% | 567 |
| mn_ps | 100.0% | 336 |

## Detection

**Compatible accuracy: 95.6%** over 6645 renderings.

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

- conversion exact-match: **91.2%**
- conversion token-accuracy: **98.8%**
- detection compatible accuracy: **95.6%**
- guard accuracy: **93.3%**
