# Vocabulary conversion

<!-- agent-hint
covers: how convert_vocabulary swaps pt-BR and pt-PT words and phrases, which pairs it uses and what it never changes
source: `desacordo_ortografico/vocabulary.py`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/vocabulary.md > $d/v.txt && python -I -m doctest $d/v.txt
see: `api.md`, `quickstart.md`, `index.md`
-->

`convert_vocabulary` replaces the words and phrases that differ between Brazilian and European Portuguese. It does not change spelling or grammar. For spelling, use `convert`.

## Convert a text

```python
>>> from desacordo_ortografico import convert_vocabulary
>>> convert_vocabulary("Pego o ônibus e tomo café da manhã.", "pt-BR", "pt-PT")
'Pego o autocarro e tomo pequeno-almoço.'
>>> convert_vocabulary("O telemóvel está no comboio.", "pt-PT", "pt-BR")
'O celular está no trem.'
```

`source` and `target` are `"pt-BR"` or `"pt-PT"`. Any other value raises `ValueError`. When both are equal, the text comes back unchanged.

## What the function matches

- A phrase matches as a whole. "Carteira de motorista" becomes "carta de condução" and the match runs before any single word.
- A match must start and end on a word boundary. "tremer" keeps its "trem".
- Matching ignores case. The result keeps the case of the source: "Ônibus" gives "Autocarro", "ÔNIBUS" gives "AUTOCARRO".
- When a word has more than one target form, the first form is used.
- When the two forms differ in gender, the determiner and the possessive right before the word follow: "a tela" gives "o ecrã", "na tela" gives "no ecrã" and "o meu time" gives "a minha equipa". "dele" and "dela" agree with the owner and stay. The function reads the genders from the `pos` field of the pair, which lists the Brazilian gender first. Only those tokens change.

```python
>>> convert_vocabulary("Abri a tela na tela.", "pt-BR", "pt-PT")
'Abri o ecrã no ecrã.'
>>> convert_vocabulary("Ônibus, ÔNIBUS e ônibus.", "pt-BR", "pt-PT")
'Autocarro, AUTOCARRO e autocarro.'
>>> convert_vocabulary("Vou tremer no trem.", "pt-BR", "pt-PT")
'Vou tremer no comboio.'
```

## Plurals

A plural converts when both forms of the pair have a plain -s plural. That is the case when the first word of each form ends in a vowel and the form has no hyphen: "tela" and "ecrã" give "telas" and "ecrãs". In a phrase, the first word takes the -s: "carteiras de motorista". The plural determiners and possessives swap with the gender as before: "as telas" gives "os ecrãs".

A pair with another plural rule is converted in the singular only. A form that ends in a consonant, in -ão, or has a hyphen is such a form: "ônibus", "trem", "celular", "pedágio", "usuário", "café da manhã" and "caminhão". After a plural determiner, such a word stays as written, so that "os ônibus" is not turned into "os autocarro".

## Known limit

Adjectives, participles and other words that agree with the noun stay as written. "A tela quebrada" gives "O ecrã quebrada". Numerals such as "duas" do not follow the gender change either. Check such a text by hand.

## What the function never changes

A word in the false-friend list of `tugalex` stays as written, in both directions. The word has a different sense in each lect, so a swap would change the meaning. "rapariga" is one such word.

```python
>>> convert_vocabulary("A rapariga chegou.", "pt-PT", "pt-BR")
'A rapariga chegou.'
```

## Where the pairs come from

The pairs come from `tugalex` (`br_to_pt_map`, `pt_to_br_map` and `false_friends`). Each pair cites the Priberam dictionary entry of each side. The function uses only the pairs with the status `supported` or `partial`: the Priberam entry of at least one side carries its regional label. Pairs with the status `unlabelled` are not used.

`vocabulary_revision()` returns the version of `tugalex` that supplies the pairs.

---
[← Portal benchmark](portal_benchmark.md) · [Home](index.md)
