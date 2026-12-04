# Grammar conversion

<!-- agent-hint
covers: how convert_grammar turns the pt-BR auxiliary haver before a past participle into ter for pt-PT, the cues that must hold, and the forms it leaves alone
source: `desacordo_ortografico/grammar.py`, `desacordo_ortografico/data/grammar_haver_ter.json`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/grammar.md > $d/g.txt && python -I -m doctest $d/g.txt
see: `vocabulary.md`, `api.md`, `index.md`
-->

`convert_grammar` changes one verb pattern. It replaces the auxiliary *haver* by *ter* when a cue shows that *haver* is an auxiliary. It does not change vocabulary or spelling. For vocabulary, use `convert_vocabulary`. For spelling, use `convert`.

## Convert a text

```python
>>> from desacordo_ortografico import convert_grammar
>>> convert_grammar("Ele havia sido avisado.", "pt-BR", "pt-PT")
'Ele tinha sido avisado.'
>>> convert_grammar("Ele havia pedido ajuda.", "pt-BR", "pt-PT")
'Ele tinha pedido ajuda.'
>>> convert_grammar("Haviam dito que sim.", "pt-BR", "pt-PT")
'Tinham dito que sim.'
>>> convert_grammar("Havia-o visto ontem.", "pt-BR", "pt-PT")
'Tinha-o visto ontem.'
```

`source` and `target` are `"pt-BR"` or `"pt-PT"`. Any other value raises `ValueError`. The function converts only from pt-BR to pt-PT. For every other pair, the text comes back unchanged.

## The rule

The function changes a form of *haver* when all of these hold:

1. The form is followed by a past participle in the invariable masculine singular. Such a participle ends in *-ado*, *-ido* or *-ído*, or it is *ido*, or it is on the irregular list: *feito*, *dito*, *visto*, *entregue* and so on.
2. At most one adverb from this list stands between the form and the participle: *já*, *ainda*, *sempre*, *nunca*, *também*, *não*, *apenas*, *só*, *quase*, *sequer*.
3. At least one cue holds:
   - The form is not third person singular. *Haviam*, *havíamos*, *houveram* and the other plural and second person forms are never existential. They always convert.
   - The participle is *sido*.
   - A subject pronoun or an object clitic stands before the form. One adverb from *não*, *já*, *nunca*, *ainda*, *também* or *sempre* may stand between them.
     A subject pronoun after a preposition is not a cue, and a cue must stand in the same clause: punctuation between the cue and the form breaks it.
   - An enclitic follows the form, as in *havia-o*.

The auxiliary takes the same person and tense of *ter*. The participle stays as written. The first letter keeps its case: "Havia" gives "Tinha", and "HAVIA" gives "TINHA".
A template slot, such as `{havia pedido}`, stays unchanged, and a word in a slot is never a cue.

```python
>>> convert_grammar("Se houvéssemos ido, saberíamos.", "pt-BR", "pt-PT")
'Se tivéssemos ido, saberíamos.'
>>> convert_grammar("Não o havia visto.", "pt-BR", "pt-PT")
'Não o tinha visto.'
>>> convert_grammar("Haviam-se esquecido do jantar.", "pt-BR", "pt-PT")
'Tinham-se esquecido do jantar.'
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
- A third person singular form with no cue. An existential *haver* before a noun or a participle used as a noun stays as written.

```python
>>> convert_grammar("Havia pedido de ajuda.", "pt-BR", "pt-PT")
'Havia pedido de ajuda.'
>>> convert_grammar("Houve feriado.", "pt-BR", "pt-PT")
'Houve feriado.'
>>> convert_grammar("Havia gelado na mesa.", "pt-BR", "pt-PT")
'Havia gelado na mesa.'
```

- A subject pronoun after a preposition, which is not a cue:

```python
>>> convert_grammar("Para ele havia pedido de sobra.", "pt-BR", "pt-PT")
'Para ele havia pedido de sobra.'
```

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

The rule favours precision. A third person singular auxiliary with no cue stays as written, so some true auxiliaries do not convert:

```python
>>> convert_grammar("Havia já chegado quando liguei.", "pt-BR", "pt-PT")
'Havia já chegado quando liguei.'
>>> convert_grammar("Depois de haver feito tudo, saiu.", "pt-BR", "pt-PT")
'Depois de haver feito tudo, saiu.'
```

Check such a sentence by hand when it must read as European Portuguese.

---
[← Vocabulary conversion](vocabulary.md) · [Home](index.md)
