# Data files and datasets

<!-- agent-hint
covers: which JSON data file holds which rule or word table, how each row cites its source, and how the Hugging Face datasets are built
source: `desacordo_ortografico/data/*.json`, `desacordo_ortografico/lexicon.py`, `benchmark/publish_hf.py`, `tools/mark_archaism_names.py`
generated: no
verify: python -c 'import json; t=open("docs/data.md", encoding="utf-8").read(); p="desacordo_ortografico/data/"; n=len(json.load(open(p+"spelling.json", encoding="utf-8"))["rows"]); v=json.load(open(p+"volp_ao1990_br.json", encoding="utf-8")); c=json.load(open(p+"circumflex_backward.json", encoding="utf-8")); e=json.load(open(p+"accent_reform_1971_73.json", encoding="utf-8"))["vocabulary_1943"]; w=["The spelling table: %s rows" % format(n, ","), "| %s pt-BR spelling decisions" % format(len(v), ","), "%d rows toward `reforma_1911` and %d toward `etymological`" % (len(c["reforma_1911"]), len(c["etymological"])), "%d entries of the ABL *Pequeno Vocabulário Ortográfico* of 1943, with %d accented forms" % (len(e), sum(len(r["forms"]) for r in e))]; bad=[x for x in w if x not in t]; assert not bad, bad' && diff <(ls desacordo_ortografico/data | LC_ALL=C sort) <(grep -o '^| `[a-z0-9_]*\.json`' docs/data.md | tr -d '|` ' | LC_ALL=C sort) && d=$(mktemp -d) && sed '/^```/d' docs/data.md > $d/x.txt && python -I -m doctest $d/x.txt
see: `api.md`, `orthographies.md`, `index.md`
-->

This page lists the data files that ship in the wheel, says what each one holds, and describes the Hugging Face datasets that the repository builds from them. Every data file is JSON. Most rule files carry an `_about` note and a `_sources` list. The three `grammar_*.json` files have one `source` field, `volp_ao1990_br.json` is a plain list whose rows each have a `source`, and the two detector models cite no source. The word tables cite a source per row.

## Files in the wheel

| File | Holds |
|---|---|
| `spelling.json` | The spelling table: 12,448 rows. Each row has `form`, `era`, `target`, `value`, `curated` and `source`. It holds the AO1990 word maps, the pre-1911 archaisms, and the 1911 words that no rule reaches (`quási` gives `quase`, `cena` gives `scena` backward). Each row of the 1911 words quotes its clause. The table is maintained by hand in this repository. The `source` of each row gives its provenance, for example a tugalex 2.x list, a dictionary entry or a clause of a reform. |
| `volp_ao1990_br.json` | 1,822 pt-BR spelling decisions. Each row cites its source: 1,654 quote the ABL *Vocabulário Ortográfico da Língua Portuguesa* (VOLP), 66 cite Priberam, and 102 record that no source decides the word. |
| `base_iv.json` | The AO1990 Base IV classification of consonant sequences: the keep, drop and dual lists. |
| `differential_accents.json` | The differential accents that the AO1990 drops and keeps, and the accents that return backward. |
| `accent_reform_1971_73.json` | The differential circumflex lists of the Brazilian law of 1971, and the kept forms. `vocabulary_1943` has 130 entries of the ABL *Pequeno Vocabulário Ortográfico* of 1943, with 163 accented forms. The fields of an entry are `forms` (only the forms printed with the accent), `pdf_page` (the page of the PDF file, not the printed number) and `entry` (the printed text). [The sources page](sources.md#the-1971-and-1973-accents) links the PDF. |
| `lexicalized_hyphens.json` | The compounds that AO1990 Base XV 1º Obs. joins into one word. |
| `hyphen_loanwords.json` | The hyphenated loanwords that the VOLP (pt-BR) and the *Vocabulário Ortográfico do Português* (VOP, pt-PT) mark as foreign. The prefix join leaves the rows of each variety as written: `mini-system` stays at ao1990-br and br_1971. |
| `ptbr_divergences.json` | The PT/BR divergence pairs and the nasal-vowel alternation (`connosco` and `conosco`). |
| `sister_markers.json` | The markers that the guard uses for Mirandese, Galician and Barranquenho, and the English, Spanish and Portuguese function words. |
| `mwl.json` | The Mirandese word rows of `mwl.py`: Convencao 1999 forms and their Primeira Adenda spellings. Each row cites the public Convencão PDF and ISBN, its printed page, and Ferreira's public `Scrita i assentos` page with the saved-copy line; a form without a row passes through unchanged. |
| `circumflex_backward.json` | The words that a backward pass writes without the circumflex: 7 rows toward `reforma_1911` and 17 toward `etymological`. Each row quotes the counts of the bare and accented form in the 13 pre-1911 books. `get_lexicon()` exposes the two lists as `reform1911_bare_backward` and `etymological_bare_backward`. |
| `foreign_words.json` | 6 forms (4 words and 2 plurals: apartheid, affaire, hall, byte, apartheids, bytes) that the VOP or the VOLP marks as foreign, and that the 1911 digraph and geminate rules would rewrite. `get_lexicon()` exposes them as `foreign_words`, the forms the 1911 rules leave as written. |
| `locution_names.json` | 38 AO1990 locutions with a proper noun in them, which keeps its capital (bálsamo do Canadá). Each row gives the form of the ILTEC Portal Novo Acordo list. `get_lexicon()` exposes them as `locution_names`, keyed by the lowercase form. |
| `grammar_haver_ter.json` | The forms, cues, participles, clitics and pronouns that `convert_grammar` uses for the *haver* to *ter* swap. Its `source` field names the grammar sources. See [grammar.md](grammar.md). |
| `grammar_estar_gerund.json` | The forms of *estar*, the perfect auxiliaries that allow *estado*, the irregular gerunds and the words that are not gerunds, for the *estar* + gerund to *estar a* + infinitive swap. Its `source` field names the grammar sources. See [grammar.md](grammar.md). |
| `grammar_clitic_placement.json` | The auxiliaries, the words that keep a clitic before the verb, the nouns that end like an infinitive and the sentence-start lists for the clitic placement rule of `convert_grammar`. Its `source` field names the grammar sources. See [grammar.md](grammar.md). |
| `detector_nb.json` | The shipped Naive Bayes model of `detect(method="nb")`. |
| `detector_perceptron.json` | The shipped averaged perceptron of `detect(method="perceptron")`. |

`get_lexicon()` loads these files, except the two detector models, and exposes them as maps. `ml.get_detector_model()` loads the detector models. [The API reference](api.md#lexicon) lists the maps.

## Check a row

Each row of the spelling table names its norm and its source:

```python
>>> import json
>>> from importlib.resources import files
>>> rows = json.loads(files("desacordo_ortografico").joinpath("data/spelling.json").read_text(encoding="utf-8"))["rows"]
>>> sorted(rows[0])
['curated', 'era', 'form', 'source', 'target', 'value']
>>> sum(r["era"] == "reforma_1911" for r in rows)
27
```

## Hugging Face datasets

`benchmark/publish_hf.py --spelling` builds the datasets `TigreGotico/archaisms_pt`, `TigreGotico/AO1990_pt-PT` and `TigreGotico/AO1990_pt-BR` from the spelling table of the checkout. Each CSV keeps the line order of the file on the Hub and takes its spellings from the table. Each file drops the line of an old form that no older norm wrote. These are aréia, réida and zéida, the pt-BR co-directora, zoelectricidade and dielectricidade, and the pre-1911 phlegmon.

`--dry-run DIR` writes each CSV and its dataset card to `DIR/<dataset>/` and uploads nothing. `--upload --base DIR` uploads a reviewed dry run. A change to the table reaches the Hub only after an upload. The script needs `huggingface_hub`, which the package does not install.

Language models wrote a parallel silver corpus, and no person checked it. It is published as [TigreGotico/desacordo_ortografico](https://huggingface.co/datasets/TigreGotico/desacordo_ortografico). The [benchmark README](../benchmark/README.md) describes it. Scores on the silver corpus measure agreement with the cleaned silver corpus, not accuracy on independent data, because the library's maps helped to clean the AO1990 cells.

---
[← Orthographies](orthographies.md) · [Home](index.md) · [Sources →](sources.md)
