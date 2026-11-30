# desacordo_ortografico benchmark

Corpus: `silver_corpus.jsonl` — 1329 parallel sentences (6645 renderings across 5 norms).

## Conversion

| pair | exact-match | token-acc |
|------|-------------|-----------|
| etymological->pt_1973 | 1323/1329 = 99.5% | 100.0% |
| etymological->ao1990-pt | 1302/1329 = 98.0% | 99.8% |
| etymological->ao1990-br | 1211/1329 = 91.1% | 98.4% |
| pt_1973->ao1990-pt | 1306/1329 = 98.3% | 99.8% |
| br_1971->ao1990-br | 1324/1329 = 99.6% | 100.0% |
| ao1990-pt->ao1990-br | 1208/1329 = 90.9% | 98.4% |
| ao1990-br->ao1990-pt | 1202/1329 = 90.4% | 98.4% |

**Overall: 95.4% exact-match, 99.3% token-accuracy over 9303 conversions.**

### Conversion accuracy by feature family

| feature | exact-match | n |
|---------|-------------|---|
| hyphen_rs | 84.4% | 385 |
| silent_pt | 92.3% | 378 |
| divergence | 93.1% | 2058 |
| months | 93.8% | 357 |
| silent_ct | 94.0% | 2688 |
| dual | 95.5% | 1358 |
| nasal | 95.8% | 3605 |
| differential | 96.3% | 511 |
| digraph | 96.9% | 2023 |
| ch_k | 97.9% | 567 |
| diphthong | 97.9% | 1015 |
| geminate | 98.0% | 1610 |
| trema | 98.5% | 819 |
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

- conversion exact-match: **95.4%**
- conversion token-accuracy: **99.3%**
- detection compatible accuracy: **92.6%**
- guard accuracy: **93.3%**
