# Grammar conversion

<!-- agent-hint
covers: how convert_grammar turns the pt-BR auxiliary haver before a past participle into ter for pt-PT, which forms it swaps and what it leaves alone
source: `desacordo_ortografico/grammar.py`, `desacordo_ortografico/data/grammar_haver_ter.json`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/grammar.md > $d/g.txt && python -I -m doctest $d/g.txt
see: `vocabulary.md`, `api.md`, `index.md`
-->

`convert_grammar` changes one verb pattern. It replaces the auxiliary *haver* by *ter* when *haver* comes before a past participle. It does not change vocabulary or spelling. For vocabulary, use `convert_vocabulary`. For spelling, use `convert`.

## Convert a text

```python
>>> from desacordo_ortografico import convert_grammar
>>> convert_grammar("Ele havia sido avisado.", "pt-BR", "pt-PT")
'Ele tinha sido avisado.'
>>> convert_grammar("Havia já chegado quando liguei.", "pt-BR", "pt-PT")
'Tinha já chegado quando liguei.'
>>> convert_grammar("Havendo terminado, saiu.", "pt-BR", "pt-PT")
'Tendo terminado, saiu.'
```

`source` and `target` are `"pt-BR"` or `"pt-PT"`. Any other value raises `ValueError`. The function converts only from pt-BR to pt-PT. For every other pair, the text comes back unchanged.

## The rule

The function changes an auxiliary of *haver* when it has these parts in order:

1. A form of *haver* that is not a present indicative form, such as *havia*, *haviam*, *houve*, *houvesse*, *haja*, *haverá*, *haveria*, *haver* or *havendo*.
2. At most one adverb from this list: *já*, *ainda*, *sempre*, *nunca*, *também*, *não*, *apenas*, *só*, *quase*, *sequer*.
3. A past participle in the invariable masculine singular. A word that ends in *-ado* or *-ido* counts, and so does a word from the irregular list, such as *feito*, *dito*, *visto* or *entregue*.

The auxiliary takes the same person and tense of *ter*. The participle stays as written. The first letter keeps its case: "Havia" gives "Tinha", and "HAVIA" gives "TINHA".

```python
>>> convert_grammar("Se houvesse sabido, teria vindo.", "pt-BR", "pt-PT")
'Se tivesse sabido, teria vindo.'
>>> convert_grammar("Depois de haver feito tudo, saiu.", "pt-BR", "pt-PT")
'Depois de ter feito tudo, saiu.'
>>> convert_grammar("Elas haviam estado lá.", "pt-BR", "pt-PT")
'Elas tinham estado lá.'
```

## Frequency

In European Portuguese *haver* + participle is correct, formal or literary, and less frequent than *ter*. In Brazilian newspapers *havia sido* is the usual form.

| Corpus | Form | Count |
|---|---|---|
| CETEMPúblico | tinha sido | 11662 |
| CETEMPúblico | havia sido | 2354 |
| CHAVE-BR Folha | havia sido | 1820 |
| CHAVE-BR Folha | tinha sido | 581 |

The counts come from the Linguateca AC/DC corpora. The data file cites the counts and the grammar quotation in its `source` field.

## What is not converted

The function leaves these forms as written:

- The present indicative *hei*, *hás*, *há*, *havemos*, *haveis* and *hão*. The form *há* is almost always existential, as in "Há dois anos".
- Existential *haver* that is not followed by a participle: "Havia muita gente na rua."
- Existential *haver* followed by a feminine or plural participle: "Havia feridos no local." and "Havia escrita na parede uma frase."
- *haver de* + infinitive: "Hei de ir a Lisboa."
- *haver* as a noun: "Os haveres da família."
- Any form with two adverbs between the auxiliary and the participle.
- Every text in the pt-PT to pt-BR direction.

```python
>>> convert_grammar("Havia muita gente na rua.", "pt-BR", "pt-PT")
'Havia muita gente na rua.'
>>> convert_grammar("Não há sido fácil.", "pt-BR", "pt-PT")
'Não há sido fácil.'
>>> convert_grammar("Ele havia sido avisado.", "pt-PT", "pt-BR")
'Ele havia sido avisado.'
```

## Known limit

An existential *haver* before a noun in *-ado* or *-ido* matches the rule. The function changes "Havia gelado na mesa." to "Tinha gelado na mesa.". Check such a sentence by hand.

---
[← Vocabulary conversion](vocabulary.md) · [Home](index.md)
