# desacordo_ortografico documentation

<!-- agent-hint
covers: every documentation page in reading order, with what the reader gets from each
source: `docs/`
generated: no
verify: diff <(ls docs/*.md | xargs -n1 basename | grep -v '^index.md$' | LC_ALL=C sort) <(grep -o '^| \[[^]]*\]([a-z_]*\.md)' docs/index.md | sed 's/.*(\(.*\))/\1/' | LC_ALL=C sort) && d=$(mktemp -d) && sed '/^```/d' docs/index.md > $d/i.txt && python -I -m doctest $d/i.txt
see: `../README.md`, `../AGENTS.md`
-->

`desacordo_ortografico` detects and converts Portuguese spelling norms. It has 29 named conversion features across eight norms. These pages show how to use it and what each rule rests on.

A conversion is a path through a graph of eight norms, applied edge by edge. Clean rules handle the regular edges (`ph` to `f`, trema, accent drops). Cited word tables handle the lexical ones (which silent consonant drops, which form a norm prefers). Some backward conversions lose information, and the result says so.

## Quickstart

```python
>>> from desacordo_ortografico import detect, convert
>>> detect("a pharmacia do theatro").id
'etymological'
>>> convert("pharmacia", "etymological", "ao1990-br")
'farmácia'
```

## Pages in reading order

| Page | You get |
|---|---|
| [quickstart.md](quickstart.md) | Install, then detect, convert and read the full result with its warnings, with real output |
| [api.md](api.md) | Every public name with its signature and default, the detection confidence table and the known limits |
| [features.md](features.md) | The 29 conversion features by edge, a chart of the words each one changes, and the rules of the word maps and the 1911 accent guess |
| [orthographies.md](orthographies.md) | The eight norms, the rules that separate them and the official source of each rule |
| [data.md](data.md) | Each JSON data file, how rows cite their source, and the Hugging Face datasets |
| [mwl.md](mwl.md) | The opt-in Mirandese Convenção 1999 to Primeira Adenda converter and norm labels |
| [sources.md](sources.md) | The saved official texts, the paragraph and quote behind each conversion feature, and the rules that no text supports |
| [portal_benchmark.md](portal_benchmark.md) | The scores of `convert()` on the ILTEC Portal «Novo Acordo» word lists, per direction |
| [vocabulary.md](vocabulary.md) | `convert_vocabulary`: the pt-BR and pt-PT word and phrase swap, the tugalex pairs it uses and the words it never changes |
| [grammar.md](grammar.md) | `convert_grammar`: the pt-BR to pt-PT swaps of auxiliary *haver* for *ter* before a participle and of *estar* + gerund for *estar a* + infinitive, the forms they swap and the forms they leave alone |

## Pick a starting page

| You want to | Start with |
|---|---|
| Convert or detect text | [quickstart.md](quickstart.md) |
| Swap pt-BR and pt-PT words | [vocabulary.md](vocabulary.md) |
| Swap pt-BR *haver* + participle for *ter*, or *estar* + gerund for *estar a* + infinitive | [grammar.md](grammar.md) |
| Look up a function or a default | [api.md](api.md) |
| Turn one conversion feature on or off, or see what it does | [features.md](features.md) |
| Know why a form converts the way it does | [orthographies.md](orthographies.md) |
| Add or correct a word row | [data.md](data.md) |
| Find the official paragraph behind a rule | [sources.md](sources.md) |
| Change the repository | [AGENTS.md](../AGENTS.md) |

The [benchmark README](../benchmark/README.md) describes the silver corpus and the scoring scripts. The [tools README](../tools/README.md) describes the data-building and chart scripts.

---
[Home](../README.md) · [Quickstart →](quickstart.md)
