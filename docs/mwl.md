# Mirandese spelling norms

<!-- agent-hint
covers: the opt-in Mirandese Convenção 1999 to Primeira Adenda converter and the per-sentence norm labels
source: `desacordo_ortografico/mwl.py`, `desacordo_ortografico/data/mwl.json`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/mwl.md > $d/m.txt && python -I -m doctest $d/m.txt
see: `api.md`, `orthographies.md`, `data.md`, `index.md`
-->

The `desacordo_ortografico.mwl` module is a separate, opt-in Mirandese frontend. It does not change the Portuguese `detect()` or `convert()` calls or the sister-language guard.

## Convert Convencão 1999 spelling

`convert_mwl(text, source, target)` supports only `mwl-convencao-1999` to `mwl-adenda`. It converts seven word rows: `fiêrro→fierro`, `fuônte→fuonte`, `muôrte→muorte`, `puôrta→puorta`, `tiêmpo→tiempo`, `tiêrra→tierra`, and `yê→ye`.

```python
>>> from desacordo_ortografico.mwl import convert_mwl
>>> convert_mwl("A muôrte de l home.", "mwl-convencao-1999", "mwl-adenda")
'A muorte de l home.'
>>> convert_mwl("Tiêrra i puôrta.", "mwl-convencao-1999", "mwl-adenda")
'Tierra i puorta.'
```

A form without a row passes through unchanged. Case and punctuation are preserved. The optional til in `ũa`, `algũa`, `dũa`, `ningũa`, and `niũa` is not forced, and `coraçon` and `coração` are not Adenda variants.

The output can still contain Convenção forms. Plurals and other words without a row pass through, so the result is not always fully Adenda text. Input is NFC-normalized before conversion.

Pre-Convenção text is flag-only. A conversion pair that touches `mwl-pre-convencao` raises `ValueError`, as does every other unsupported pair.

## Detect and label a norm

`detect_mwl(text)` returns one label for the spelling evidence in the text. `label_mwl(text)` returns one `(sentence, label)` pair per sentence. The label ids are:

- `mwl-pre-convencao`
- `mwl-convencao-1999`
- `mwl-adenda`

```python
>>> from desacordo_ortografico.mwl import detect_mwl, label_mwl
>>> detect_mwl("A muôrte de l home.")
'mwl-convencao-1999'
>>> detect_mwl("A muorte de l home.")
'mwl-adenda'
>>> label_mwl("A muôrte de l home. A muorte de l home.")
[('A muôrte de l home.', 'mwl-convencao-1999'), ('A muorte de l home.', 'mwl-adenda')]
```

No evidence returns `None`. Pre-Convenção evidence wins over the other labels, and Convenção evidence wins over Adenda evidence when a sentence contains both.

## Sources

The Convenção rows cite the [Convenção Ortográfica da Língua Mirandesa](https://mirandadodouro.jfreguesia.com/images/stories/PDF/convencaomirandes.pdf), ISBN 972-96404-5-9, printed pp. 26–27. The Adenda statement and the Adenda word forms cite Amadeu Ferreira, [Scrita i assentos](https://sendim.net/gramatica/scrita). The pre-Convenção grave-accent rule cites Leite de Vasconcellos, *Estudos de philologia mirandesa*, vol. 1 (1900), printed p. 197, §21 d), [Internet Archive](https://archive.org/details/estudosdephilolo01vascuoft).

---

[← Orthographies](orthographies.md) · [Home](index.md) · [Data files →](data.md)
