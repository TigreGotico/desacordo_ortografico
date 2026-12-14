# Grammar conversion

<!-- agent-hint
covers: how convert_grammar turns the pt-BR auxiliary haver before a past participle into ter, and estar + gerund into estar a + infinitive, for pt-PT, the cues that must hold, and the forms it leaves alone
source: `desacordo_ortografico/grammar.py`, `desacordo_ortografico/data/grammar_haver_ter.json`, `desacordo_ortografico/data/grammar_estar_gerund.json`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/grammar.md > $d/g.txt && python -I -m doctest $d/g.txt
see: `vocabulary.md`, `api.md`, `index.md`
-->

`convert_grammar` changes two verb patterns. It replaces the auxiliary *haver* by *ter* when a cue shows that *haver* is an auxiliary. It replaces *estar* + gerund by *estar a* + infinitive. It does not change vocabulary or spelling. For vocabulary, use `convert_vocabulary`. For spelling, use `convert`.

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

## The haver rule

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

## The progressive rule

The function replaces a form of *estar* and the gerund that follows it by the same form of *estar*, the word *a* and the infinitive of the verb.

```python
>>> convert_grammar("Estou comendo uma maçã.", "pt-BR", "pt-PT")
'Estou a comer uma maçã.'
>>> convert_grammar("Ele está lendo um livro.", "pt-BR", "pt-PT")
'Ele está a ler um livro.'
>>> convert_grammar("Estou trabalhando hoje.", "pt-BR", "pt-PT")
'Estou a trabalhar hoje.'
>>> convert_grammar("Ele está pondo a mesa.", "pt-BR", "pt-PT")
'Ele está a pôr a mesa.'
>>> convert_grammar("Nós havíamos estado trabalhando.", "pt-BR", "pt-PT")
'Nós tínhamos estado a trabalhar.'
```

The rule changes a match when all of these hold:

1. The first word is a form of *estar* in any person, tense or mood. This includes the infinitive *estar*, the gerund *estando* and the participle *estado*.
2. The gerund stands right after it, with only white space between the two words.
3. The gerund ends in *-ando*, *-endo* or *-indo*, or it is *pondo* or a compound of it, and it is not on the list of words that are not gerunds.
4. For *estado* only: a form of *ter* or *haver* stands before it, as in *tem estado*. The word *estado* is also a noun, so *o estado vendo tudo* stays as written.

The infinitive comes from the ending: *-ando* gives *-ar*, *-endo* gives *-er*, *-indo* gives *-ir*. The gerund *pondo* gives *pôr*, and a compound gives *-por* with no accent: *compondo* gives *compor*, *dispondo* gives *dispor*. Other gerunds in *-ondo* never convert. The case of the gerund carries to the infinitive and to the word *a*: "ESTOU COMENDO" gives "ESTOU A COMER".

A gerund in title case is a proper name and stays as written: *Fernando*, *Armando*, *Orlando* and *Rolando*. A gerund in lower case or in capitals converts.

A gerund that follows a converted gerund after *e* or *ou* converts too, and takes its own *a*: "Está comendo e bebendo." gives "Está a comer e a beber." The chain stops at the first word that is not a gerund.

The words *lindo*, *findo*, *tremendo*, *horrendo*, *estupendo*, *brando*, *blando*, *nefando*, *execrando*, *venerando*, *memorando*, *quando*, *comando*, *bando*, *mando* and *remendo* end like a gerund but are not gerunds. Words in *-undo* never match, and a word in *-ondo* other than *pondo* never converts, so *fundo*, *segundo*, *mundo*, *redondo*, *profundo* and *hediondo* stay as written.

```python
>>> convert_grammar("Entre os presentes estava Fernando Henrique Cardoso.", "pt-BR", "pt-PT")
'Entre os presentes estava Fernando Henrique Cardoso.'
>>> convert_grammar("Está comendo e bebendo.", "pt-BR", "pt-PT")
'Está a comer e a beber.'
>>> convert_grammar("A sopa está linda.", "pt-BR", "pt-PT")
'A sopa está linda.'
>>> convert_grammar("O poço está fundo.", "pt-BR", "pt-PT")
'O poço está fundo.'
>>> convert_grammar("Está em segundo lugar.", "pt-BR", "pt-PT")
'Está em segundo lugar.'
```

### Sources and varieties

Cunha and Cintra (Nova Gramática do Português Contemporâneo, p. 397, on aspect) give both forms: «leio / estou lendo (ou estou a ler)». They write that the periphrasis of *estar* + gerund, or of the infinitive after the preposition *a*, «estende-se a todos os modos e tempos do sistema verbal». The book does not assign the two forms to varieties.

Santos (2022, ELG 14, p. 21, footnote 23) quotes Segura (2013: 136, cf. 137). The gerund construction «tem plena vitalidade nos dialetos do Alentejo, do Algarve, e também dos Açores e da Madeira». The footnote also names Viseu and northern Trás-os-Montes.

Petter, M. (2022), the afterword in Osório, P. (ed.), *Da Fonologia à Lexicografia: o Português de Angola*, p. 131, is a secondary source. It cites Barbosa (1999): «o emprego do gerúndio (estou falando…), em construções que o PE, num processo que se iniciou no final do século XVIII e se consolidou no século XX (Barbosa, 1999), passou a usar o infinitivo gerundivo (a+infinitivo: estou a falar)». European Portuguese changed from the gerund to *a* + infinitive between the late 18th and the 20th century. Brazilian Portuguese keeps the older gerund.

The rule writes the standard European form. The gerund after *estar* is also correct in southern and island European Portuguese dialects. A text for a reader of those dialects needs no conversion. The data file `grammar_estar_gerund.json` repeats these sources in its `source` field.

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

The function leaves these haver forms as written:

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

```python
>>> convert_grammar("Havia muita gente na rua.", "pt-BR", "pt-PT")
'Havia muita gente na rua.'
>>> convert_grammar("Não há sido fácil.", "pt-BR", "pt-PT")
'Não há sido fácil.'
>>> convert_grammar("Ele havia sido avisado.", "pt-PT", "pt-BR")
'Ele havia sido avisado.'
```

The function leaves these progressive forms as written:

- A gerund with an enclitic: *Estou fazendo-o.*
- A gerund that does not stand right after *estar*: *Ele estava, sem dúvida, comendo.* and *Estou me lavando.* The first example has words between the two, and the second has a clitic.
- Other auxiliaries with a gerund: *andar*, *ficar*, *continuar*, *viver*. Example: *Ele anda comendo mal.*
- The colloquial Brazilian forms *tô*, *tá* and *tava*.
- A template slot, and a form of *estar* inside a slot.
- Gerunds that a comma joins: "Estava lendo, escrevendo e pensando." gives "Estava a ler, escrevendo e pensando." Only *e* and *ou* extend the conversion.
- Every text in the pt-PT to pt-BR direction, and any pair of equal lects.

```python
>>> convert_grammar("Estou fazendo-o agora.", "pt-BR", "pt-PT")
'Estou fazendo-o agora.'
>>> convert_grammar("Ele estava, sem dúvida, comendo.", "pt-BR", "pt-PT")
'Ele estava, sem dúvida, comendo.'
>>> convert_grammar("Ele anda comendo mal.", "pt-BR", "pt-PT")
'Ele anda comendo mal.'
>>> convert_grammar("Estou comendo uma maçã.", "pt-PT", "pt-BR")
'Estou comendo uma maçã.'
```

## Known limit

The haver rule favours precision. A third person singular auxiliary with no cue stays as written, so some true auxiliaries do not convert:

```python
>>> convert_grammar("Havia já chegado quando liguei.", "pt-BR", "pt-PT")
'Havia já chegado quando liguei.'
>>> convert_grammar("Depois de haver feito tudo, saiu.", "pt-BR", "pt-PT")
'Depois de haver feito tudo, saiu.'
```

Check such a sentence by hand when it must read as European Portuguese.

---
[← Vocabulary conversion](vocabulary.md) · [Home](index.md)
