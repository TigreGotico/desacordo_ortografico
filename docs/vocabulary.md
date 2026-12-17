# Vocabulary conversion

<!-- agent-hint
covers: how convert_vocabulary swaps pt-BR and pt-PT words and phrases, which pairs it uses and how it translates false friends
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
- A pair that the tugalex table marks `"direction": "br-to-pt"` converts only from pt-BR. Toward pt-BR its European form stays as written, because that form has another common sense.
- When the two forms differ in gender, the chain of agreeing words right before the word follows. "a tela" gives "o ecrã", "na tela" gives "no ecrã", "o meu time" gives "a minha equipa" and "um dos times" gives "uma das equipas". "dele" and "dela" agree with the owner and stay. The function reads the genders from the `pos` field of the pair, which lists the Brazilian gender first. Only those tokens change.
- The chain is read from the noun leftwards. It has these parts, and nothing else joins it:
  1. Any number of post-determiners directly before the noun: "outra", "mesmo", "próprio", "primeiro", "segundo", "último", "novo", "único", "dois" and the possessives.
  2. At most one core determiner: an article, a demonstrative or a contraction, such as "do", "pelo" or "nesse".
  3. Before a definite article or a demonstrative ("todos esses times" gives "todas essas equipas"), at most one pre-determiner: "todo", "toda", "todos", "todas", "ambos" or "ambas". The pre-determiner agrees in number with that word and in gender with the noun.
  4. Before a plural contraction of "de" ("dos", "das", "desses", "daquelas"), at most one partitive: "um", "uma", "nenhum", "algumas", "dois" and the others like them. "cada um dos" gives "cada uma das". The contractions "num", "numa", "dum" and "duma" are partitives too: "Num dos times." gives "Numa das equipas.".
- Two determiners joined by "ou" or by "nem ... nem" agree together when they stand directly before the noun: "um ou outro time" gives "uma ou outra equipa", and "nem uma nem outra tela" gives "nem um nem outro ecrã".
- Without a core determiner, a pre-determiner or a partitive directly before the noun is the chain: "Toda tela quebrou." gives "Todo ecrã quebrou.".
- A cardinal numeral with one form for both genders, such as "três", "quatro", "cem" or a digit, is skipped when the chain is read. It keeps its form: "Os três times chegaram." gives "As três equipas chegaram.", and "As 3 telas" gives "Os 3 ecrãs".
- An adjective with one form for both genders that stands before a noun is skipped in the same way. The list is "melhor", "pior", "maior", "menor", "grande", "jovem", "principal", "excelente", "atual" and "actual", with their plurals. A plural one makes the noun plural: "As melhores telas" gives "Os melhores ecrãs", and "Os melhores guarda-redes" gives "Os melhores goleiros". A word of this list that is not before a noun does not join the chain: "Vi melhor a tela." gives "Vi melhor o ecrã.".
- A word before the article keeps its form. "a outra" in "a outra a geladeira" keeps "outra", and "Ele comeu todo o bolo e viu a tela." gives "Ele comeu todo o bolo e viu o ecrã.": "todo" belongs to "bolo", not to "tela".

```python
>>> convert_vocabulary("Abri a tela na tela.", "pt-BR", "pt-PT")
'Abri o ecrã no ecrã.'
>>> convert_vocabulary("Todo o time chegou.", "pt-BR", "pt-PT")
'Toda a equipa chegou.'
>>> convert_vocabulary("Mesmo o time perdeu.", "pt-BR", "pt-PT")
'Mesmo a equipa perdeu.'
>>> convert_vocabulary("A melhor tela.", "pt-BR", "pt-PT")
'O melhor ecrã.'
>>> convert_vocabulary("Os melhores guarda-redes.", "pt-PT", "pt-BR")
'Os melhores goleiros.'
>>> convert_vocabulary("Vi melhor a tela.", "pt-BR", "pt-PT")
'Vi melhor o ecrã.'
>>> convert_vocabulary("A bela tela.", "pt-BR", "pt-PT")
'A bela ecrã.'
>>> convert_vocabulary("Deu à jovem telas novas.", "pt-BR", "pt-PT")
'Deu à jovem ecrãs novos.'
>>> convert_vocabulary("Entregou à jovem geladeira", "pt-BR", "pt-PT")
'Entregou ao jovem frigorífico'
>>> convert_vocabulary("ruas pedestres", "pt-BR", "pt-PT")
'ruas peões'
>>> convert_vocabulary("um ou outro grande time", "pt-BR", "pt-PT")
'uma ou outra grande equipa'
>>> convert_vocabulary("Uma comprou a tela e a outra a geladeira.", "pt-BR", "pt-PT")
'Uma comprou o ecrã e a outra o frigorífico.'
>>> convert_vocabulary("Nem uma nem outra tela.", "pt-BR", "pt-PT")
'Nem um nem outro ecrã.'
>>> convert_vocabulary("Ônibus, ÔNIBUS e ônibus.", "pt-BR", "pt-PT")
'Autocarro, AUTOCARRO e autocarro.'
>>> convert_vocabulary("Vou tremer no trem.", "pt-BR", "pt-PT")
'Vou tremer no comboio.'
```

## Adjective agreement

When a swap changes the gender of a noun, the adjective right after the noun follows. "A minha tela nova." gives "O meu ecrã novo.", and "As minhas telas novas." gives "Os meus ecrãs novos.". The genders come from the `pos` field of the pair. When the two forms have the same gender, nothing after the noun changes.

```python
>>> convert_vocabulary("A minha tela nova.", "pt-BR", "pt-PT")
'O meu ecrã novo.'
>>> convert_vocabulary("A tela grande quebrou.", "pt-BR", "pt-PT")
'O ecrã grande quebrou.'
>>> convert_vocabulary("O usuário novo chegou.", "pt-BR", "pt-PT")
'O utilizador novo chegou.'
```

The limits:

- The adjective must be the next word on the same line. A comma, a conjunction or another word between the noun and the adjective ends the step.
- Only adjectives on a fixed list change. The list holds the words with a regular -o/-a form, such as "novo", "quebrado" and "pequeno", a few words in -or (-ora) and a few in -ês (-esa). The singular and the plural change.
- An adjective with one form for both genders ("grande", "verde", "feliz") and any other word stays as written. A verb after the noun stays as written. The list holds no word that has a form equal to a finite verb form: "limpo", "estreito" and "leve" are not listed, so "A tela limpa sozinha." gives "O ecrã limpa sozinha.".
- The step does not read a word that is part of the agreement chain of a later noun.

## What is not converted

The function leaves a word alone when it is part of a URL, an e-mail address, a file name, a hashtag or a handle. A word is in an address when its whitespace-delimited token has `/`, `@`, `#` or a dot followed by a letter.

```python
>>> convert_vocabulary("Vê https://banheiro.com hoje.", "pt-BR", "pt-PT")
'Vê https://banheiro.com hoje.'
>>> convert_vocabulary("Escreve para ônibus@mail.com.", "pt-BR", "pt-PT")
'Escreve para ônibus@mail.com.'
>>> convert_vocabulary("Siga @rojão e #banheiro.", "pt-BR", "pt-PT")
'Siga @rojão e #banheiro.'
```

A capitalised word that does not open a sentence is a name. The function leaves a name alone, and so the determiner before it. A word that opens a sentence is a name when a capitalised word follows it on the same line. A word in capitals is not a name. A word that opens a sentence and is followed by a lower-case word converts as usual.

```python
>>> convert_vocabulary("Moro na Rua do Banheiro.", "pt-BR", "pt-PT")
'Moro na Rua do Banheiro.'
>>> convert_vocabulary("O Sr. Rojão chegou.", "pt-BR", "pt-PT")
'O Sr. Rojão chegou.'
>>> convert_vocabulary("Banheiro ocupado.", "pt-BR", "pt-PT")
'Casa de banho ocupada.'
>>> convert_vocabulary("Tela Silva abriu a porta.", "pt-BR", "pt-PT")
'Tela Silva abriu a porta.'
```

## Template slots

A template slot holds a name that a caller fills later. The function leaves every slot unchanged, with its content. The slot forms are `{name}`, `{{name}}`, `<name>`, `%(name)s`, `%s`, `%d`, `$name` and `${name}`. A brace without a closing brace is ordinary text, and so are square brackets.

```python
>>> convert_vocabulary("Olá {usuário}, abra a {tela} com o mouse.", "pt-BR", "pt-PT")
'Olá {usuário}, abra a {tela} com o rato.'
>>> convert_vocabulary("Abra a {tela}.", "pt-BR", "pt-PT")
'Abra a {tela}.'
>>> convert_vocabulary("Veja [tela].", "pt-BR", "pt-PT")
'Veja [ecrã].'
```

## Plurals

The regular plural of the first word of a form depends on its last letter. A vowel takes -s: "tela" gives "telas". The letters -r and -z take -es: "utilizador" gives "utilizadores". The letter -m takes -ns: "trem" gives "trens". A head in -l takes -ais after -a ("animal" gives "animais"), -óis after -o ("lençol" gives "lençóis") and -uis after -u ("azul" gives "azuis"). After -e, it takes -éis ("papel" gives "papéis") unless the word has a written accent, which then takes -eis ("telemóvel" gives "telemóveis"). A head in -il has no regular plural here. In a phrase, the first word takes the plural: "carteiras de motorista". The plural determiners and possessives swap with the gender as before: "as telas" gives "os ecrãs".

A pair converts its plural only when both forms have a regular plural. "celular" has the plural "celulares" and "telemóvel" has the plural "telemóveis", so "Comprei dois celulares." gives "Comprei dois telemóveis.". A form in -ão, a form in -il and a form with a hyphen have no regular plural here: "fácil" and "guarda-redes". After a plural determiner, such a word stays as written, unless its pair lists the plural. A pair can list the plural of each form in the `plural` field of `tugalex`. The function then uses the listed plural in place of the regular one: "caminhões" gives "camiões", "cafés da manhã" gives "pequenos-almoços" and "goleiros" gives "guarda-redes". A word in -s has one form for both numbers. It is plural when the chain before it has a plural word or a number other than one, and then it takes the plural of the other form: "Os ônibus chegaram." gives "Os autocarros chegaram.", and "O ônibus chegou." gives "O autocarro chegou.".

```python
>>> convert_vocabulary("Os usuários entraram.", "pt-BR", "pt-PT")
'Os utilizadores entraram.'
>>> convert_vocabulary("Os trens chegaram.", "pt-BR", "pt-PT")
'Os comboios chegaram.'
>>> convert_vocabulary("Comprei dois celulares.", "pt-BR", "pt-PT")
'Comprei dois telemóveis.'
```

"guarda-redes" has one form for both numbers, so the determiner gives the number. Without a determiner, the word takes the singular.

```python
>>> convert_vocabulary("Os caminhões chegaram.", "pt-BR", "pt-PT")
'Os camiões chegaram.'
>>> convert_vocabulary("Os cafés da manhã são caros.", "pt-BR", "pt-PT")
'Os pequenos-almoços são caros.'
>>> convert_vocabulary("Os guarda-redes caíram.", "pt-PT", "pt-BR")
'Os goleiros caíram.'
>>> convert_vocabulary("O guarda-redes caiu.", "pt-PT", "pt-BR")
'O goleiro caiu.'
```

## Words with both genders

Some words have one form for both genders: "guarda-redes" in pt-PT is masculine or feminine, and "goleiro" in pt-BR is masculine only. When the source word has both genders, the target has one, and the determiners before the word have the other gender, the function leaves the word and the determiners as written. "A guarda-redes caiu." stays, and so do "As guarda-redes caíram." and "Uma guarda-redes nova.". The same holds for a false friend that the data marks with both genders on the source side. A pair with both genders on both sides converts as usual: "A punguista fugiu." gives "A carteirista fugiu.".

A preposition "a" has the form of a feminine article, and the function does not tell them apart. "Deu a bola a guarda-redes" stays as written.

```python
>>> convert_vocabulary("A guarda-redes caiu.", "pt-PT", "pt-BR")
'A guarda-redes caiu.'
>>> convert_vocabulary("Uma guarda-redes nova.", "pt-PT", "pt-BR")
'Uma guarda-redes nova.'
>>> convert_vocabulary("A punguista fugiu.", "pt-BR", "pt-PT")
'A carteirista fugiu.'
>>> convert_vocabulary("Deu a bola a guarda-redes", "pt-PT", "pt-BR")
'Deu a bola a guarda-redes'
```

## Known limit

An adjective before the noun that is not in the list of the chain step ends the chain: "A bela tela" gives "A bela ecrã". An adjective of the chain list with the other number than the noun does not belong to the noun, so the chain stays: "Deu à jovem telas novas." gives "Deu à jovem ecrãs novos.". When the numbers match, the sentence is ambiguous: "jovem" can be a noun or an adjective, and "Entregou à jovem geladeira" gives "Entregou ao jovem frigorífico". The adjective "pedestre" after a noun that is not a cue converts as the person: "ruas pedestres" gives "ruas peões". An adjective that is not directly after the noun, or not on the list of the adjective step, stays as written: "A tela está quebrada" gives "O ecrã está quebrada". A preposition "a" before a noun changes as an article: "Vou a tela" gives "Vou o ecrã". The function does not tell the preposition from the article. A word that stands before an article and is not a pre-determiner keeps its form. "Mesmo o time perdeu" gives "Mesmo a equipa perdeu". An article before a coordinated pair keeps its form: "Vi a mesma ou outra tela." gives "Vi a mesmo ou outro ecrã.", where "a" should be "o" (issue #210). Check such a text by hand. When the data gives a false friend no single gender on one side, the determiner before it stays as written: "Comprei uma camisola nova." gives "Comprei uma suéter nova."

## False friends

A false friend is a word that has a different sense in each lect. The function chooses the sense from the sentence that holds the word. The sentence ends at `.`, `!`, `?`, `…` or a line break.

1. A sense is chosen when one of its cue words occurs in the same sentence. The word itself does not count as a cue.
2. Without a cue, the default sense of the source lect is chosen.
3. The word takes the equivalent of the chosen sense. When that sense has no equivalent, the word stays as written.

A false friend never goes through the pair table. Its plural takes the plural of its equivalent. The plural of a false friend is its regular -s plural, or for a word in -ão, its -ões, -ães or -ãos plural: "rojões" is the plural of "rojão". The plural of the equivalent is the plural that `tugalex` stores for it, when it stores one: "pedestres" gives "peões", and "abacaxis" gives "ananases". Otherwise it is formed as described above. An equivalent with no plural of either kind leaves the word as written.

When the two lects give the false friend different genders, the determiner and the possessive before it follow the gender of the equivalent, as for a pair. Adjectives do not follow. The determiner and possessive stay as written when the data gives a gender of "mf" or none on either side.

```python
>>> convert_vocabulary("Fiquei na bicha do supermercado.", "pt-PT", "pt-BR")
'Fiquei na fila do supermercado.'
>>> convert_vocabulary("Ele pagou propina ao fiscal.", "pt-BR", "pt-PT")
'Ele pagou suborno ao fiscal.'
>>> convert_vocabulary("Paguei a propina da universidade.", "pt-PT", "pt-BR")
'Paguei a propina da universidade.'
>>> convert_vocabulary("O banheiro está ocupado.", "pt-BR", "pt-PT")
'A casa de banho está ocupado.'
>>> convert_vocabulary("Foi a lançar rojões.", "pt-BR", "pt-PT")
'Foi a lançar foguetes.'
>>> convert_vocabulary("O banheiro da praia salvou a criança.", "pt-PT", "pt-BR")
'O salva-vidas da praia salvou a criança.'
>>> convert_vocabulary("Os pedestres esperam.", "pt-BR", "pt-PT")
'Os peões esperam.'
>>> convert_vocabulary("Comprei dois abacaxis.", "pt-BR", "pt-PT")
'Comprei dois ananases.'
>>> convert_vocabulary("As garotas chegaram.", "pt-BR", "pt-PT")
'As raparigas chegaram.'
>>> convert_vocabulary("As pedestres esperam.", "pt-BR", "pt-PT")
'As pedestres esperam.'
>>> convert_vocabulary("Faixa de pedestres.", "pt-BR", "pt-PT")
'Passadeira.'
```

The third sentence stays as written. Its cue "universidade" selects the pt-PT sense of "propina", and that sense has no pt-BR equivalent in the data. The adjective in "O banheiro está ocupado." stays "ocupado", because a verb stands between it and the noun. The cue "praia" selects the lifeguard sense of "banheiro" in pt-PT, and "O banheiro está ocupado." without a cue keeps its bathroom sense.

## Where the pairs come from

The pairs come from `tugalex` (`br_to_pt_map`, `pt_to_br_map` and `false_friends`). Each pair cites the Priberam dictionary entry of each side. The function uses the pairs with the status `supported`, `partial` or `ruled`. For `supported` and `partial`, the Priberam entry of at least one side carries its regional label. For `ruled`, no entry carries a label and a native speaker ruled that the pair holds: "sorvete" gives "gelado" and "xícara" gives "chávena". Pairs with the status `unlabelled` are not used.

Some words are in the false-friend table, because one of their senses is the same in both varieties. "suco" gives "sumo" for the drink and stays in "suco gástrico". "lixeira" gives "caixote do lixo" for the bin, and stays for the dump ("lixeira municipal") and for the deleted files of a computer.

```python
>>> convert_vocabulary("Tomei um suco e um sorvete numa xícara.", "pt-BR", "pt-PT")
'Tomei um sumo e um gelado numa chávena.'
>>> convert_vocabulary("A lixeira da cozinha. A lixeira municipal.", "pt-BR", "pt-PT")
'O caixote do lixo da cozinha. A lixeira municipal.'
>>> convert_vocabulary("O café está gelado.", "pt-PT", "pt-BR")
'O café está gelado.'
```

`vocabulary_revision()` returns the version of `tugalex` that supplies the pairs.

---
[← Portal benchmark](portal_benchmark.md) · [Home](index.md) · [Grammar conversion →](grammar.md)
