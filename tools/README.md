# Tools

<!-- agent-hint
covers: the scripts under tools/: the name-marker step of the spelling table, the documentation chart builder and the portuguesaletra scraper and publisher
source: `tools/mark_archaism_names.py`, `tools/build_docs_plots.py`, `tools/scrape_portuguesaletra.py`, `tools/publish_portuguesaletra_hf.py`
generated: no
verify: for f in tools/*.py; do python -m py_compile "$f" || exit 1; done
see: `../docs/index.md`, `../docs/data.md`, `../AGENTS.md`
-->

This folder holds the scripts that build the data and the charts of the repository. Four scripts live here. Each section below shows the command and what it makes.

## `scrape_portuguesaletra.py`

A small, stdlib-only client that scrapes the *Acordo Ortográfico* category of [portuguesaletra.com](https://portuguesaletra.com/category/acordo-ortografico/) into a dataset of words whose spelling the 1990 reform touched.

Each article documents one vocábulo with a fixed, labelled layout. The layout holds the pre-1990 European form (`Ortografia Antiga _1945`), the pre-1990 Brazilian form (`Ortografia Antiga _1943`), the AO1990 valid forms (`vocábulo(s) válido(s)`) and an `observações` note. The client parses each article into one JSON record.

```bash
python tools/scrape_portuguesaletra.py -o tools/portuguesaletra_ao.jsonl --delay 0.4
```

It walks the 263 category pages, then streams ~6.5k records to disk (flushed per row). Polite by default: a real User-Agent, a delay between requests, retries with back-off, and it honours the site's robots.txt (which only blocks `/cgi-bin` and named bad bots).

### Record schema

```json
{
  "slug": "protectorato-ou-protetorato-ao",
  "url":  "https://portuguesaletra.com/acordo-ortografico/protectorato-ou-protetorato-ao/",
  "title": "Protectorato ou Protetorato",
  "eu_1945": ["protectorato"],          // pre-1990 European form(s)
  "br_1943": ["protetorato"],           // pre-1990 Brazilian form(s)
  "ao1990":  ["protetorato"],           // AO1990 valid form(s)
  "notes":   "situação anterior é alterada!",
  "changed":    true,                   // from the observação note (true|false|null)
  "eu_changed": true,                   // European pre-1990 form not among the AO1990 forms
  "br_changed": false                   // Brazilian pre-1990 form not among the AO1990 forms
}
```

### Dataset

One run gave 6,568 words. Of these, **2,897** have a changed European or Brazilian spelling. The changes cover every AO1990 mechanism: silent c/p (`protectorato→protetorato`), open diphthong (`mongolóide→mongoloide`), prefix hyphen → doubled r/s (`anti-sepsia→antissepsia`, `ultra-sonoro→ultrassonoro`), and lexicalised hyphenation (`neo-romântica→neorromântica`).

The output `.jsonl` is git-ignored and the script can regenerate it. The content comes from portuguesaletra.com, so check the terms of the site before you redistribute it.

## `mark_archaism_names.py`

Sets `"name": true` on the archaism rows of `desacordo_ortografico/data/spelling.json` whose value is a Wikidata given name, and `"common": true` on such a row whose value is also in the word set. It adds the marker sentence to `_about` and the Wikidata entry to `_sources` when they are missing. It edits the table in place and keeps the layout of one row per line.

```bash
python tools/mark_archaism_names.py /path/to/given_names.csv.gz [TABLE]
```

The given-name list is the `given_names.csv.gz` that tugalex ships. The spelling table is maintained by hand in this repository, and the `source` of each row gives its provenance.

## `publish_portuguesaletra_hf.py`

Uploads the scraped words to the Hugging Face dataset `TigreGotico/acordo-ortografico-lexicon`, with a dataset card that credits the source site. It needs `huggingface_hub`, which the package does not install, and the `.jsonl` file that the scraper writes.

```bash
python tools/publish_portuguesaletra_hf.py --data tools/portuguesaletra_ao.jsonl
```

`--repo` names another dataset, and `--private` makes the dataset private. The script prints the number of words and the number of changed words when the upload ends.

## `build_docs_plots.py`

Draws the chart of [the features page](../docs/features.md): how many distinct words of the silver corpus each conversion feature changes. It uses only the standard library to draw, and it writes a light and a dark SVG to `docs/assets/`.

```bash
python tools/build_docs_plots.py --count   # recount with the package, write docs/assets/feature_words.json
python tools/build_docs_plots.py --write   # draw the two SVG files from the counts
python tools/build_docs_plots.py --check   # exit 1 when an SVG differs from its drawing
```

`--count` converts every distinct word of three routes with all features on, and again once per feature with that feature off. It needs the package installed. The test `tests/test_docs_plots.py` runs the check of `--check`.

---
[Documentation index](../docs/index.md)
