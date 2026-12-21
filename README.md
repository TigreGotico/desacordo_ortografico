# desacordo_ortografico

<!-- agent-hint
covers: what the package does, how to install it and the first detect and convert calls
source: `desacordo_ortografico/__init__.py`, `desacordo_ortografico/convert.py:convert`, `desacordo_ortografico/detect.py:detect`, `desacordo_ortografico/mwl.py`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' README.md > $d/r.txt && python -I -m doctest $d/r.txt
see: `docs/index.md`, `docs/quickstart.md`, `docs/mwl.md`, `AGENTS.md`
-->

`desacordo_ortografico` converts Portuguese text between spelling norms: the pre-1911 etymological writing, the Reforma de 1911, the Brazilian norms of 1943 and 1971, the European norms of 1945 and 1973, and the Acordo Ortográfico de 1990 (AO1990) in its European and Brazilian forms. It also detects which norm a text follows. The Portuguese `detect()` and `convert()` calls flag Mirandese, Galician and Barranquenho text instead of converting it; the separate opt-in `mwl` module converts seven sourced Mirandese Convenção 1999 word rows to the Primeira Adenda (see [docs/mwl.md](docs/mwl.md)).

Try it in your browser: [TigreGotico/desacordo_ortografico on Hugging Face](https://huggingface.co/spaces/TigreGotico/desacordo_ortografico).

## Install

```bash
pip install desacordo_ortografico
```

## Quick start

```python
>>> from desacordo_ortografico import detect, convert
>>> detect("a pharmacia do theatro").id
'etymological'
>>> detect("o facto é óptimo").id
'pt_1973'
>>> convert("pharmacia", "etymological", "ao1990-br")
'farmácia'
>>> convert("a acção directa", "pre-ao1990-pt", "ao1990-pt")
'a ação direta'
```

The command line does the same:

```bash
desacordo convert --from pre-ao1990-pt --to ao1990-pt "a acção directa"
```

The pt-BR and pt-PT word swap is a separate function, `convert_vocabulary`:

```python
>>> from desacordo_ortografico import convert_vocabulary
>>> convert_vocabulary("Pego o ônibus e tomo café da manhã.", "pt-BR", "pt-PT")
'Pego o autocarro e tomo pequeno-almoço.'
```

## Documentation

The documentation starts at [docs/index.md](docs/index.md).

| Page | You get |
|---|---|
| [docs/quickstart.md](docs/quickstart.md) | Install, detection, conversion, the command line and the full result object, with real output |
| [docs/api.md](docs/api.md) | Every public name, its signature and its default |
| [docs/features.md](docs/features.md) | The 28 conversion features and what each one changes |
| [docs/orthographies.md](docs/orthographies.md) | The eight norms, their graph and the official source of each rule |
| [docs/data.md](docs/data.md) | The JSON data files and the Hugging Face datasets |
| [docs/vocabulary.md](docs/vocabulary.md) | `convert_vocabulary`: the pt-BR and pt-PT word and phrase swap and the words it never changes |
| [docs/grammar.md](docs/grammar.md) | `convert_grammar`: the pt-BR to pt-PT swaps of auxiliary *haver* for *ter* before a participle and of *estar* + gerund for *estar a* + infinitive |
| [docs/sources.md](docs/sources.md) | The saved official texts and the quote behind each conversion rule |
| [docs/portal_benchmark.md](docs/portal_benchmark.md) | The scores of `convert()` on the ILTEC Portal word lists |

## License

Apache-2.0.
