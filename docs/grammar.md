# Grammar conversion

<!-- agent-hint
covers: how convert_grammar turns the pt-BR auxiliary haver before a past participle into ter, estar + gerund into estar a + infinitive, and a proclitic pronoun into an enclitic one, for pt-PT, the cues that must hold, and the forms it leaves alone
source: `desacordo_ortografico/grammar.py`, `desacordo_ortografico/data/grammar_haver_ter.json`, `desacordo_ortografico/data/grammar_estar_gerund.json`, `desacordo_ortografico/data/grammar_clitic_placement.json`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/grammar.md > $d/g.txt && python -I -m doctest $d/g.txt
see: `vocabulary.md`, `api.md`, `index.md`
-->

`convert_grammar` changes three patterns. It replaces the auxiliary *haver* by *ter* when a cue shows that *haver* is an auxiliary. It replaces *estar* + gerund by *estar a* + infinitive. It moves an unstressed pronoun after the verb. It does not change vocabulary or spelling. For vocabulary, use `convert_vocabulary`. For spelling, use `convert`.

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

Oliveira, Cunha and Gonçalves (2004, *Journal of Portuguese Linguistics* 3: 141-173), "Aspectual Verbs in European and Brazilian Portuguese", is the primary source for the variety split. On p. 149 they write that the aspectual verbs «co-occur with a + Inf in standard contemporary EP» and that «in BP we find that these aspectual verbs can appear with Gerund or with a + Inf». Note 13 on the same page adds: «in some southern dialects the Gerund construction is also available to some extent».

Two corpus counts show the size of the split. On p. 151, for Brazilian Portuguese (NILC/S. Carlos corpus): «está / estão + Ger appears 24340 times, the corresponding construction with a + Inf comes out only 47 times». In note 15 on p. 153, for European Portuguese (Natura/Público corpus): «4372 occurrences of the infinitival construction with estar against 27 occurrences of the gerundive construction».

Cunha and Cintra (Nova Gramática do Português Contemporâneo, p. 397, on aspect) give both forms: «leio / estou lendo (ou estou a ler)». They write that the periphrasis of *estar* + gerund, or of the infinitive after the preposition *a*, «estende-se a todos os modos e tempos do sistema verbal». The book does not assign the two forms to varieties.

Santos (2022, ELG 14, p. 21, footnote 23) quotes Segura (2013: 136, cf. 137). The gerund construction «tem plena vitalidade nos dialetos do Alentejo, do Algarve, e também dos Açores e da Madeira». The footnote also names Viseu and northern Trás-os-Montes.

Petter, M. (2022), the afterword in Osório, P. (ed.), *Da Fonologia à Lexicografia: o Português de Angola*, p. 131, is a secondary source that supports the history. It cites Barbosa (1999): «o emprego do gerúndio (estou falando…), em construções que o PE, num processo que se iniciou no final do século XVIII e se consolidou no século XX (Barbosa, 1999), passou a usar o infinitivo gerundivo (a+infinitivo: estou a falar)». European Portuguese changed from the gerund to *a* + infinitive between the late 18th and the 20th century. Brazilian Portuguese keeps the older gerund.

The rule writes the standard European form. The gerund after *estar* is also correct in southern and island European Portuguese dialects. A text for a reader of those dialects needs no conversion. The data file `grammar_estar_gerund.json` repeats these sources in its `source` field.

## The clitic rule

Brazilian Portuguese puts the unstressed pronoun before the verb. European Portuguese puts it after the verb, unless a word calls for the pronoun before the verb. The rule covers the pronouns *me*, *te*, *se*, *nos*, *vos*, *lhe* and *lhes*. It does not cover *o*, *a*, *os* and *as*: they are also articles, and they change form after some verbs (*fazê-lo*). The rule has two parts.

### Verbal locution

An auxiliary, a clitic and an infinitive move to the auxiliary and the infinitive with the clitic after it. The auxiliary is a finite form of *dever*, *poder*, *querer*, *ir* or *vir*, with no preposition before the infinitive. The infinitive ends in *-ar*, *-er*, *-ir*, *-or* or *-ôr*. The spelling of the infinitive stays as written, so the rule works with the spelling of either norm.

```python
>>> convert_grammar("Você deve se registrar antes de sexta-feira.", "pt-BR", "pt-PT")
'Você deve registrar-se antes de sexta-feira.'
>>> convert_grammar("Eles vão me buscar à estação.", "pt-BR", "pt-PT")
'Eles vão buscar-me à estação.'
>>> convert_grammar("Ela quer te ver amanhã.", "pt-BR", "pt-PT")
'Ela quer ver-te amanhã.'
```

The clitic stays before the auxiliary when a word that calls for proclisis stands in the same clause before the auxiliary. The clause starts after the last comma, semicolon, colon, dash, bracket or sentence end. A pause between the word and the verb ends its effect, so a text such as "Ontem, vou me deitar cedo." converts. These words keep the clitic where it is:

- negative words: *não*, *nunca*, *jamais*, *ninguém*, *nada*, *nem*, *tampouco*, *nenhum*, *nenhuma*
- interrogative and relative words: *que*, *quem*, *qual*, *quais*, *quanto* and its forms, *como*, *onde*, *quando*, *porque*, *porquê*
- conjunctions: *se*, *embora*, *conforme*, *enquanto*, *caso*, *logo*, *conquanto*, *contanto*, *consoante*
- adverbs: *bem*, *mal*, *ainda*, *já*, *sempre*, *só*, *talvez*, *também*, *até*, *apenas*
- indefinites: *todo*, *tudo*, *alguém*, *outro*, *qualquer*, *ambos* and their forms
- *ou* twice in the clause (*ou ... ou*)

The book names only some of these words and ends its lists with «etc.». The data file lists the words that the rule uses: the book's examples and a short set of the same classes. The rule counts a word anywhere in the clause before the auxiliary, not only right before it. This keeps more clitics before the verb than the book requires, because a wrong conversion is worse than none.

```python
>>> convert_grammar("Você não deve se registrar.", "pt-BR", "pt-PT")
'Você não deve se registrar.'
>>> convert_grammar("Quem pode se lembrar?", "pt-BR", "pt-PT")
'Quem pode se lembrar?'
>>> convert_grammar("Todos devem se registrar.", "pt-BR", "pt-PT")
'Todos devem se registrar.'
>>> convert_grammar("Ontem, vou me deitar cedo.", "pt-BR", "pt-PT")
'Ontem, vou deitar-me cedo.'
```

The clitic *se* moves only before an infinitive on the list `se_infinitives` of the data file (*casar*, *lembrar*, *deitar*, *registrar*, *vestir*, *queixar* and other pronominal verbs). The word after the infinitive must also be the end of the clause, a preposition other than the bare *a* (*com*, *de*, *em*, *ao*, *para* and so on), because *a* can be the article of an object, a short adverb (*cedo*, *já*, *hoje*, *aqui* and so on) or *e*, *ou*, *mas*, *que*, *quando* or *porque*. A bare object after the infinitive means that *se* is the conjunction. Otherwise *se* can be the conjunction, as in "Eu vou se puder.", where *puder* is a future subjunctive. Regular verbs have the same future subjunctive and infinitive, so only the list is safe. The other clitics are never conjunctions and move before any infinitive.

```python
>>> convert_grammar("Eu vou se puder.", "pt-BR", "pt-PT")
'Eu vou se puder.'
>>> convert_grammar("Eu vou se chegar a tempo.", "pt-BR", "pt-PT")
'Eu vou se chegar a tempo.'
>>> convert_grammar("Eu vou se encontrar tempo.", "pt-BR", "pt-PT")
'Eu vou se encontrar tempo.'
>>> convert_grammar("Ele vai se casar com ela.", "pt-BR", "pt-PT")
'Ele vai casar-se com ela.'
```

The rule does not change a gerund (*ia se escurecendo*), an auxiliary with a preposition (*precisa de se deitar*, *tem que me deitar*) or other auxiliaries (*começar a*, *acabar de*). A short list of nouns that end like an infinitive, such as *bar*, *lar* and *favor*, stays: *Ele vai nos bar* keeps *nos*.

### Sentence start

A sentence that starts with a clitic and a finite verb gives the verb first and the clitic after it. The first word of the sentence keeps its capital letter.

```python
>>> convert_grammar("Me desculpe.", "pt-BR", "pt-PT")
'Desculpe-me.'
>>> convert_grammar("Lhe peço desculpa.", "pt-BR", "pt-PT")
'Peço-lhe desculpa.'
>>> convert_grammar("Se trata de um erro.", "pt-BR", "pt-PT")
'Trata-se de um erro.'
```

Four limits apply:

- The clitics are *me*, *te*, *lhe*, *lhes* and *vos*. *Nos* at the start of a sentence is usually the contraction *em os*, as in "Nos jardins", so it never moves.
- *Se* moves only before *trata* or *tratam* and then *de*, *do*, *da*, *dos*, *das*, *dum* or *duma*. *Se* at the start of a sentence is mostly a conjunction ("Se puder, venha.", "Se você quiser, venha."), and a verb such as *chama* or *vê* does not tell the two apart.
- A future or conditional verb stays, because its clitic goes inside the verb (*Me dirá* gives *Dir-me-á* in European Portuguese). The rule finds these verbs by their ending: *-rei*, *-rás*, *-rá*, *-remos*, *-reis*, *-rão*, *-ria*, *-rias*, *-ríamos*, *-ríeis*, *-riam*.
- A word in title case after the clitic is a name (*Te Deum*) and stays.

### Not converted

The proclisis of a main clause with a subject and no attractor (*eu me sento*) stays as written. The book calls proclisis in main clauses a Brazilian preference, but a rule that moves it needs a parse of the clause, and a wrong guess changes the meaning of the text.

### Sources

Cunha and Cintra, Nova Gramática do Português Contemporâneo, «Colocação dos pronomes átonos», pp. 323-331:

- p. 323: the book says that in the cultured language the usual position can be avoided, «sendo por vezes conflitantes, no particular, a norma portuguesa e a brasileira».
- pp. 324-327: proclisis after negative words, interrogative words, exclamative and optative sentences, subordinate clauses, after «certos advérbios (bem, mal, ainda, já, sempre, só, talvez, etc.)» when «não há pausa que os separe», and with *ambos* and the indefinites «(todo, tudo, alguém, outro, qualquer, etc.)». With a pause, enclisis can occur.
- pp. 328-330, verbal locutions: «Sempre a ênclise ao infinitivo ou ao gerúndio» (*O roupeiro veio interromper-me*; *Que poderá dizer-nos aquele rato de biblioteca?*). After a word that calls for proclisis, the pronoun goes before the auxiliary. Otherwise it can follow the auxiliary (*Vão-me buscar*). Those examples set the auxiliaries without a preposition: *vir*, *poder* and *ir*. The rule adds *dever* and *querer*, which take an infinitive in the same way.
- pp. 330-331: «A colocação dos pronomes átonos no Brasil, principalmente no colóquio normal, difere da atual colocação portuguesa». a) A sentence can start with a clitic, «especialmente com a forma me» (*Me desculpe se falei demais*). b) Proclisis in absolute, main and coordinate clauses. c) «a próclise ao verbo principal nas locuções verbais» (*não posso te dizer mais*).

The data file `grammar_clitic_placement.json` repeats these sources in its `source` field.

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
