# desacordo_ortografico benchmark

Corpus: `silver_corpus.jsonl` — 1329 parallel sentences (6645 renderings across 5 norms).

## Conversion

| pair | exact-match | token-acc |
|------|-------------|-----------|
| etymological->pt_1973 | 1323/1329 = 99.5% | 100.0% |
| etymological->ao1990-pt | 1302/1329 = 98.0% | 99.8% |
| etymological->ao1990-br | 1211/1329 = 91.1% | 98.4% |
| pt_1973->ao1990-pt | 1306/1329 = 98.3% | 99.8% |
| br_1971->ao1990-br | 1102/1329 = 82.9% | 98.2% |
| ao1990-pt->ao1990-br | 1092/1329 = 82.2% | 97.4% |
| ao1990-br->ao1990-pt | 1206/1329 = 90.7% | 98.4% |

**Overall: 91.8% exact-match, 98.9% token-accuracy over 9303 conversions.**

### Conversion accuracy by feature family

| feature | exact-match | n |
|---------|-------------|---|
| silent_pt | 74.3% | 378 |
| hyphen_rs | 82.6% | 385 |
| dual | 82.7% | 1358 |
| silent_ct | 88.9% | 2688 |
| divergence | 90.3% | 2058 |
| months | 91.3% | 357 |
| differential | 91.8% | 511 |
| nasal | 91.8% | 3605 |
| digraph | 95.0% | 2023 |
| geminate | 95.3% | 1610 |
| trema | 96.1% | 819 |
| diphthong | 97.1% | 1015 |
| ch_k | 97.7% | 567 |
| mn_ps | 100.0% | 336 |

## Detection

**Compatible accuracy: 92.6%** over 6645 renderings.

Confusion (nominal norm -> predicted, raw counts; off-diagonal often reflects norms that are spelling-identical for a given sentence):

| nominal \ predicted | ao1990 | ao1990-br | ao1990-pt | br_1971 | etymological | pt_1973 |
|---|---|---|---|---|---|---|
| etymological | 226 | 0 | 246 | 0 | 403 | 454 |
| pt_1973 | 462 | 0 | 319 | 0 | 1 | 547 |
| ao1990-pt | 804 | 1 | 524 | 0 | 0 | 0 |
| br_1971 | 555 | 397 | 15 | 224 | 0 | 138 |
| ao1990-br | 783 | 325 | 112 | 0 | 0 | 109 |

## Sister-language guard

**Accuracy: 93.3%** over 15 samples.

## Summary

- conversion exact-match: **91.8%**
- conversion token-accuracy: **98.9%**
- detection compatible accuracy: **92.6%**
- guard accuracy: **93.3%**
