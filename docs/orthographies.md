# The Portuguese orthographies

<!-- agent-hint
covers: the norms the library models, the rules that separate them and the official source of each rule
source: `desacordo_ortografico/eras.py`, `desacordo_ortografico/rules/`, `desacordo_ortografico/convert.py`, `desacordo_ortografico/data/spelling.json`
generated: no
verify: d=$(mktemp -d) && sed '/^```/d' docs/orthographies.md > $d/o.txt && python -I -m doctest $d/o.txt
see: `api.md`, `quickstart.md`, `index.md`
-->

A reference for the norms this library models, the rules that separate them, and the official sources. The central fact: Portuguese orthography is a **(variant × era) matrix**. From 1911 to the late 2000s two official standards ran in parallel: a European/PALOP line and a Brazilian line. AO1990 permits divergent forms.

| id | norm |
|----|------|
| `etymological` | pre-1911 pseudo-etymological spelling |
| `reforma_1911` | Reforma Ortográfica de 1911 (Portugal) |
| `br_1943` | Formulário Ortográfico de 1943 (Brazil) |
| `pt_1945` | Convenção Luso-Brasileira de 1945 (Portugal and PALOP) |
| `br_1971` | accent mini-reform, Lei 5.765 (Brazil) |
| `pt_1973` | accent mini-reform, Decreto-Lei 32/73 (Portugal) |
| `ao1990-pt`, `ao1990-br` | Acordo Ortográfico de 1990, European and Brazilian |

The norms form a graph. Each arrow is one edge, and a conversion runs the edges between its two norms.

```mermaid
flowchart LR
    E[etymological] -->|reform_1911| R[reforma_1911]
    R -->|pt_1911_to_1945| P45[pt_1945]
    P45 -->|accent_1973| P73[pt_1973]
    P73 -->|ao1990_pt| APT[ao1990-pt]
    R -->|br_1911_to_1943| B43[br_1943]
    B43 -->|accent_1971| B71[br_1971]
    B71 -->|ao1990_br| ABR[ao1990-br]
    APT <-->|ptbr_divergence| ABR
```

The European and PALOP line runs etymological, 1911, 1945, 1973, AO1990 (PT). The Brazilian line runs etymological, 1911, 1943, 1971, AO1990 (BR). The two AO1990 norms connect through the PT/BR divergence edge. The graph has eight norms and eight edges. `convert()` runs the edges of the path with the fewest edges. A conversion between the two pre-1990 lines passes through AO1990:

```python
>>> from desacordo_ortografico.eras import find_path
>>> [name for name, _, _ in find_path("pt_1973", "br_1971")]
['ao1990_pt', 'ptbr_divergence', 'ao1990_br']
```

One conversion per edge shows the range:

```python
>>> from desacordo_ortografico import convert
>>> convert("pharmacia", "etymological", "reforma_1911")
'farmácia'
>>> convert("Tambêm êle quási sabia", "reforma_1911", "pt_1945")
'Também ele quase sabia'
>>> convert("Tambêm êle quási sabia", "reforma_1911", "br_1943")
'Também êle quase sabia'
>>> convert("êle sôbre", "br_1943", "br_1971")
'ele sobre'
>>> convert("a acção do director", "pt_1973", "ao1990-pt")
'a ação do diretor'
>>> convert("a freqüência da idéia", "br_1971", "ao1990-br")
'a frequência da ideia'
>>> convert("o facto", "ao1990-pt", "ao1990-br")
'o facto'
```

Each transform is flagged **deterministic** (a clean, reversible regex) or **lexical** (needs an exception list, usually one-way).

## Pre-1911: etymological / pseudo-etymological

No official norm existed. Spelling displayed real or imagined Greek/Latin ancestry. Hallmarks: Greek digraphs `ph, th, rh, ch`(=/k/), `y`, geminates `ll, nn, mm, pp, tt`, etymological silent consonants, and medial `h`. Detection is fairly deterministic because the digraphs are characteristic. Generating pre-1911 spellings is lexical.

`pharmacia→farmácia · theatro→teatro · elle→ele · anno→ano · lyrio→lírio · sciencia→sciência`

## Reforma Ortográfica de 1911 (Portugal)

First official orthography (Portaria of 1 Sept 1911, commission of Gonçalves Viana). It applied to Portugal and its colonies. **Brazil did not take part**, and this split the two orthographies.

| rule | type |
|------|------|
| `ph→f`, `th→t`, `rh→r`, `y→i` | deterministic |
| `ch`(=/k/)→`c`/`qu`, geminate reduction (keep `rr`, `ss`), drop silent consonants and medial `h` | lexical |

The Formulário reforms "todas as palavras portuguesas, ou aportuguesadas" (I, II). A loanword or a foreign name is neither, so `convert()` keeps its letters through the 1911 rules: `a pharmacia de Hollywood` gives `a farmácia de Hollywood`. [The features page](features.md#foreign-words-in-the-1911-edge) lists the letters that mark a foreign spelling, and the limits.

`detect()` labels a text `reforma_1911` from the 1911 forms that Brazilian print of 1943 does not have: `-êm` and `-êns` oxytones (tambêm, armazêns), `quási` and `qù`/`gù` (freqùente). See the detection markers in [`api.md`](api.md).

Sources: [Reforma Ortográfica de 1911](https://pt.wikipedia.org/wiki/Reforma_Ortogr%C3%A1fica_de_1911) · [A ortografia antes de 1911 (Ciberdúvidas)](https://ciberduvidas.iscte-iul.pt/consultorio/perguntas/a-ortografia-antes-de-1911/33429)

## Formulário Ortográfico de 1943 (Brazil)

ABL, 12 Aug 1943. This was Brazil's governing norm (with the 1971 amendments) until AO1990. Defining traits versus the European line: Brazil **dropped the silent c/p** (`ação`, `ótimo`, `diretor`) and used the **acute** on stressed open vowels before a nasal where Portugal used the circumflex/closed vowel (`Antônio`, `gênero`).

From the 1911 spelling, `convert()` writes `também` (rule 7.ª), `tranqüilo` (12.ª) and `ciência` (19.). It keeps the differential circumflex of `êle` and `sôbre` (14.ª). It leaves `convêm` and `contêm` as written, because from 1943 on these letters spell the plural. The 1911 words that no rule reaches are rows of the spelling table: `quási→quase`, `tam→tão`, `teem→têm`.

Source: [Formulário Ortográfico (Academia Brasileira de Letras)](https://www.academia.org.br/nossa-lingua/formulario-ortografico)

## Convenção Ortográfica Luso-Brasileira de 1945 (Portugal + PALOP)

ACL + ABL, 6 Oct 1945, Decreto 35.228. It was in force in Portugal and all PALOP until AO1990. **Brazil signed but never ratified it**, keeping the 1943 Formulário instead. This froze the two-standard system. It codified the PT/BR differences:

| phenomenon | PT-1945 | BR-1943 | type |
|---|---|---|---|
| silent c/p | `acção, óptimo, director` | `ação, ótimo, diretor` | lexical |
| open vowel before nasal | `António, fenómeno, génio` | `Antônio, fenômeno, gênio` | **deterministic** (é/ó ↔ ê/ô) |
| pronunciation divergences | `facto, húmido` | `fato, úmido` | lexical |

From the 1911 spelling, `convert()` writes `também` (Base XIII), `tranquilo` (Base XXVII) and `ciência` (the 1931 Bases, § 1.º 4.º, which Portugal adopted). The circumflex of 1911 Base XXVIII goes, except on the forms that Base XXII keeps: `êle→ele` and `côr→cor`, but `pêlo` and `pôde` stay. The accent goes only when the bare letters spell a listed Portuguese word. French `prêtres` and `être` stay, but a French word whose bare letters are listed loses the accent: `Côte` becomes `Cote`. A 1945 word that the list lacks keeps it (`môo`, `vêde`). The 1911 singular `convêm` stays as written, because from 1945 on these letters spell the plural. The 1911 words that no rule reaches are rows of the spelling table: `quási→quase`, `tam→tão`, `teem→têm`, and `scetro→ceptro` (Base VI, 2.°). The initial sc goes in the word families of 1911 Base XI, so English `scientific` in a Portuguese sentence loses it too. The rows `scena→cena` and `sciência→ciência` also go backward, so `cena` gives `scena` in 1911. An English sentence (the scientific method) stays as written, see [sister varieties](#sister-varieties). The rule itself goes one way, because its inverse would give `scenoura` from `cenoura`.

Source (official text): [Convenção Ortográfica de 1945 (Priberam)](https://www.priberam.pt/docs/AcOrtog45_73.pdf)

## Mini-reform of 1971 (BR) / 1973 (PT)

Lei 5.765/1971 (Brazil) and Decreto-Lei 32/73 (Portugal). This reform is accent-only and mostly deterministic. The base PT/BR differences are untouched.

- Abolition of the **differential circumflex** on a closed homograph list (`êle→ele, govêrno→governo, sêca→seca`): deterministic (list). Article 1 of Lei 5.765/1971 abolishes it on the closed e or o of a homograph, except in `pôde`. The list holds the words that the 1943 Formulário (14.ª) writes with it (`sôbre`, `fêz`). Each part of a hyphenated word loses it too (`fêz-se→fez-se`).

- Abolition of the **grave/circumflex on subtonic syllables** of derived words (`sòmente→somente, cafèzinho→cafezinho, ràpidamente→rapidamente`): deterministic (strip the grave accent). The letter `à` loses it only before `-mente` or a suffix that begins with z (`-zinho`, `-zada`), so the contractions `à`, `àquele` and `prà` keep it. The letters `è`, `ì`, `ò` and `ù` lose it in every word, so the contractions `ò` and `prò` lose it too ([#246](https://github.com/TigreGotico/desacordo_ortografico/issues/246)). The converter does not remove the circumflex of these syllables: `cômodamente` stays as written ([#242](https://github.com/TigreGotico/desacordo_ortografico/issues/242)).

- Abolition of the **trema of an unstressed hiatus** in Brazil (`saüdade→saudade, vaïdade→vaidade`): deterministic. The 1943 Formulário (43, Obs. 2.ª) allows this trema, and Article 1 of Lei 5.765/1971 abolishes it. The stress comes from the written accent, or from the ending of a word with no accent. The trema on a u after g or q stays (`tranqüilo`) until AO1990. A stressed `ï` or `ü` after a vowel is in a foreign word, and it stays (`Anaïs`, `naïf`).

Portugal had dropped the differential circumflex in 1945 (Base XXII), so the 1945 → 1973 edge does not apply the list.

Source: [Convenção Ortográfica de 1945 / 1973 accent reform (Priberam)](https://www.priberam.pt/docs/AcOrtog45_73.pdf)

## Acordo Ortográfico de 1990

Signed 16 Dec 1990 by the seven (then eight, with Timor-Leste) CPLP states. It took force from 2006 (2nd Protocol), and became mandatory in Brazil in 2016 and Portugal in 2015.

**Base IV, consonant sequences `cc, cç, ct, pc, pç, pt`**, is the hardest, irreducibly lexical part. Base IV 1.º d) treats the p of `mpc, mpç, mpt` the same way, and the m becomes n when the p goes (`sumptuoso`/`suntuoso`). It defines four sets:
- **keep** (pronounced everywhere): `pacto, ficção, apto, egípcio, rapto`.
- **drop** (mute everywhere): `acção→ação, óptimo→ótimo, director→diretor`. Toward pt-BR the drop also covers each VOLP word whose only valid form lacks the consonant (`efectivo→efetivo`, `abstracta→abstrata`), with its plural and, for a VOLP adjective in -o ("adj."), its feminine, and it runs in the `base-iv` feature. The 1943 Formulário (IV, 16) writes no consonant that the speaker does not say, and AO1990 Base IV 1º b names ação, acionar, afetivo, aflição, aflito, ato, coleção, coletivo, direção, diretor, exato, objeção, adoção, adotar, batizar, Egito and ótimo. The other drop words of `base_iv.json` (afecto, excepto) are the curator's extension. So a drop word stays bare even where the VOLP also lists the form with the consonant (`óptimo→ótimo`).
- **dual** (pronounced in one norm only, one spelling per norm): `facto`(PT)/`fato`(BR), `receção`(PT)/`recepção`(BR), `aspeto`(PT)/`aspecto`(BR).
- **optional** (two valid spellings in one norm, Base IV 1º c): `sector`/`setor`, `carácter`/`caráter`. Where both forms are valid in the target variety (a dual cell of that variety's AO1990 map), the choice belongs to the writer: a form that the source writes stays as written. A word that the source writes with the consonant keeps it (pt_1973 sector gives ao1990-pt sector), and a word that the source writes bare stays bare (br_1971 setor gives ao1990-pt setor). A word with one valid form takes that form. contrato and retrato stay: each is a word of its own beside contracto and retracto. For pt-BR, the ABL Vocabulário Ortográfico da Língua Portuguesa (VOLP) decides each word that `data/volp_ao1990_br.json` holds, before the AO1990 map: the VOLP lists fato and facto, so fato and facto both stay as written; it lists only cofator, so ao1990-br writes cofator. Two VOLP entries that point to each other with "cf." are two words (ótica, óptica), and neither becomes the other. Where the VOLP gives the form with the consonant for one reading of a word only, the word stays as written, because the bare form is valid for every reading: the VOLP lists coator adj. s.m. and coactor s.m., so "o ato coator" stays, and it lists faturar and no facturar, so "a empresa fatura" stays. A past participle is a reading too: the VOLP lists refletido adj. and reflectido adj., and refletir v. with no reflectir, so "o relatório foi refletido" stays. Such a row is marked "one reading" in the data file. From a pt-PT source, a bare form that pt-PT itself does not write for the word is another word: pt-PT writes facto for the fact, so a pt-PT fato is the suit and stays fato.
- **names** toward pt-BR (AO1990 Base XXI: a person, a firm, a society, a brand or a registered title can keep the spelling it was written in). A word that starts with a capital inside a sentence is a name. When the VOLP lists the form as written, the name stays as written through every edge: "e Coletivo Farra" stays, and pt_1973 "o filme Receptores" stays. When the VOLP does not list it, the name takes the form the VOLP lists: "a Correcção Fraterna" becomes "a Correção Fraterna", and ao1990-pt "Recetores" becomes "Receptores". A dual never gives a name a c or p that the source did not write. The forms the VOLP lists are the form of each VOLP row, each headword of a quote with two entries, the twin with one c or p more or fewer unless the quote rejects it, and their plurals (`Lexicon.ao_br_volp_listed`). A word with no VOLP row converts as before, except that no dual adds a consonant to it. The first word of a sentence, a word in capitals throughout, and every word of a text with no word in lowercase follow the rule for other words. A colon, an opening quote, and the period of Sr., Sra., Dr., Dra., Av., D. or S. end no sentence.

**Accentuation** is mostly deterministic:

- Drop the acute on open `éi/ói` in **paroxytones** (Base IX 3º): `idéia→ideia, heróico→heroico, jibóias→jiboias`. Oxytones keep it (`herói, papéis`), also as a part of a hyphenated word (`rói-rói`, Base XV 1º).

- Proparoxytones keep the acute too (Base XI 1º). A final `-ea`, `-eo`, `-ia`, `-ie`, `-io`, `-oa`, `-ua` or `-uo` counts as two syllables, so `alantóideo` and `einstéinio` keep it.

- Drop the circumflex on `ôo` and `-êem`: `vôo→voo, lêem→leem`.
- Drop differential accents (closed list): `pára→para, pêlo→pelo, pólo→polo, pêra→pera` (kept: `pôr, pôde, têm, vêm`).

**Trema** is abolished (`freqüência→frequência`, `vaïdade→vaidade`): deterministic. A stressed `ï` after a vowel is in a foreign word and stays (`naïf`), with a Brazil-only effect. Base XIV 1º Obs. keeps it in derivatives of foreign names, so `mülleriano` (of Müller) stays.

**Months and seasons** are lowercased: deterministic (closed list). A month that opens a sentence keeps the case it was written in, also after an opening quote: `«Janeiro chegou», disse ele.` stays as written.

**Hyphenation** (Base XVI): a prefix-vowel plus `r/s` drops the hyphen and doubles the consonant (`anti-religioso→antirreligioso`). A prefix-vowel before a different vowel joins (`auto-estradas→autoestradas`), and before the same vowel or h it keeps the hyphen (`micro-ondas`, `anti-higiénico`). co- joins before any vowel or consonant (`co-autores→coautores`, `co-fatores→cofatores`). Before h pt-PT keeps `co-herdeiro`, and pt-BR writes `coerdeiro`, as the ABL VOLP does. A loanword keeps its hyphen (`co-working`), and so does a hyphenated loanword that the VOLP or the VOP lists (`mini-system`, `anti-apartheid`), with its English plural (`mini-systems`). euro- keeps its hyphen (`euro-africano`): it is europeu reduced, and Base XV 1 writes a compound of two adjectives with the hyphen. These rules are deterministic. They run once, on the words of an AO1990 target, after the VOLP and the dual cells decide each element, so pt-PT `foto-receptores` gives pt-BR `fotorreceptores`. At `ao1990-br` the VOLP then decides the joined word. The VOLP writes `contra-erva` and `macro-jê` with the hyphen, so ao1990-br keeps them, and ao1990-pt writes `contraerva` and `macrojê`. At `ao1990-pt` the joined word drops a mute c or p by the pt-PT map, as any word does (`electro-acústica→eletroacústica`). The 1945 Acordo (Base XXIX) and the 1943 Formulário (5.º a) write the hyphen, so `pt_1973 → br_1971` keeps `co-autores` although the route passes through AO1990. The 1943 Formulário uses the hyphen only for the prefixes it lists (45, 46 5.º), so at `br_1971` an unlisted prefix joins before r or s and doubles it (`micro-sistema→microssistema`, 22), as the 1943 Pequeno Vocabulário writes microssismo. euro- (46 3.º), co-, a name inside a sentence (40) and a VOLP loanword row (`mini-system`) keep the hyphen. Lexicalized compounds (`manda-chuva→mandachuva`, `pára-quedas→paraquedas`, `pára-quedista→paraquedista`, Base XV 1º Obs.) are lexical. For `pára-quedismo` the VOLP writes `paraquedismo`, and ao1990-pt keeps `para-quedismo`, the form of the pt-PT map. A conversion between ao1990-pt and ao1990-br changes one form into the other, as for `registo` and `registro`. Base XVII 2.º drops the hyphen between de and a monosyllabic present form of haver: `hei-de→hei de`, and the same for `hás-de`, `há-de`, `heis-de` and `hão-de`.

Backward, `para-quedas`, `para-quedista` and `para-quedismo` take the accent of `pára` back (`pára-quedas`), because the 1945 Acordo and the 1943 Vocabulário write it.

**AO1990 is two targets.** It sanctions divergent PT/BR forms (Base IV §1c and the nasal-vowel alternation), so the library models `ao1990-pt` and `ao1990-br` separately.

Sources: [Base IV, das sequências consonânticas (FLiP)](https://www.flip.pt/Acordo-Ortografico/Texto/Base-IV-Das-sequencias-consonanticas/) · [Nota explicativa do AO90 (Academia das Ciências de Lisboa)](https://vocabulario.acad-ciencias.pt/index.php/ortografia/nota-explicativa-do-ao90) · [Acordo Ortográfico de 1990, texto oficial (Priberam)](https://www.priberam.pt/docs/AcOrtog90.pdf)

## Sister varieties

These languages are **not** Portuguese orthographies. The Portuguese `detect()` flags them (`NotPortuguese`) instead of a norm, and `convert()` does not read the Mirandese, Galician and Barranquenho markers, because one marker can come from a name in a Portuguese sentence (Núñez, El Niño). The separate opt-in `desacordo_ortografico.mwl` module converts only its seven sourced Convenção 1999 word rows to the Primeira Adenda; pre-Convenção text is flag-only there. See [Mirandese spelling norms](mwl.md). `convert()` keeps an English or Spanish sentence as written, and a Portuguese sentence of the same text converts. `detect()` reads these markers on the whole text, capitals included. One limit applies: when a letter marker (`ñ`, `ll`, `'h`) is the only evidence of a language, 2 or more words must hold it, and a word with a capital that is not the first word does not count, unless the whole text is in capitals. So one loanword or one name ("O niño actua.", "Peña adoptou.", "O senhor Peña e a senhora Muñoz chegaram.") does not flag a text, and "Lhéngua mirandesa." and "A naçom galega." are flagged.

- **Mirandese** (`mwl`), an Astur-Leonese language, co-official in the Terra de Miranda (Lei 7/99). Markers: word-initial `lh-`, the article `l/ls`, `you`, `bós`. To translate European Portuguese to Mirandese, use [pt2mirandese](https://github.com/TigreGotico/pt2mirandese).
- **Galician** (`gl`), the closest relative of Portuguese. The standard (RAG/ILG) uses `ñ, ll`, and the reintegrationist standard uses near-Portuguese spelling (`-çom, nom, umha`).
- **Barranquenho**, a Portuguese-Spanish contact variety of Barrancos, recognized and protected as intangible cultural heritage by **Lei 97/2021** (not co-official). Its orthography (Univ. de Évora and CM Barrancos, June 2025) is a **draft in public consultation**, not a legally adopted norm, so it is flag-only. Markers: the aspiration grapheme `h` (`maih, ehtá`), betacism (`bê, labá`), and dropped infinitive `-r`. To translate European Portuguese to Barranquenho, use [pt2barranquenho](https://github.com/TigreGotico/pt2barranquenho).
- **English** (`en`) and **Spanish** (`es`). The guard counts the function words of the language in the sentence (the, of, with; el, los, del, y) and subtracts the count of Portuguese function words (não, é, com, um, da). Each language also has token markers: spellings that no word of the tugalex word list and no form of `data/spelling.json` holds (`ght`, final `ck`, initial `wh`, final `tion`, `ness` and `ly`, `my` and `by`; initial `ll`, `ñ`, final `ión`, `iones`, `ió` and `ería`). A marker reads only a word in lowercase or the first word of the sentence, so a name (Smith, Niño) gives no evidence. A sentence part is a sentence, or a part that a full stop with no space before a capital letter makes. `convert()` and `detect()` use the same count. `detect()` reads the whole text as one part. A token marker adds at most 1 to the count of a language, only when the function words alone give a net count of 1, and only in a part of 5 words or fewer. In a part of 4 or 5 words, a word of the language's own list does not count as a marker. In a part of 3 words or fewer, it does count, so a function word that is also a marker adds 2 in total. In a part of 6 words or more, only function words count. A net count of 2 or more flags the part. The lists are in `data/sister_markers.json`. A word that is also common in Portuguese (a, no, de, que, se, para, como) is in no list.

`convert()` also keeps each code span as written: text inside backticks, and a token that holds `://` or `_`, starts with `www.`, is a path (starts with `/`, `./` or `~/`, or holds two slashes), or holds `name.ext` or `a.b()` (`https://exemplo.pt/director/actual`, `acto_director.py`, `director.actual()`). One slash between two words is not code: `acção/reacção` gives `ação/reação`. The rest of the sentence converts.

Inside a sentence, `convert()` keeps a foreign run as written: 3 or more tokens with 2 or more foreign function words or markers, one other token at most between two of them, if that token is not a Portuguese function word, and the capitalised tokens next to them. The run starts with a capital letter after the first word of the sentence. The runs are kept only when the words outside them hold no more foreign evidence than Portuguese function words. Then the rest of the sentence converts: "O director viu The Lord of the Rings ontem." gives "O diretor viu The Lord of the Rings ontem." Else the sentence is flagged or converts as a whole.

A sentence starts after `.`, `!`, `?` or `…` and a space. A full stop, `!` or `?` with no space, after two letters and before a capital letter, also ends a sentence when one of the two parts is flagged: "O director.The actual director is here." gives "O diretor.The actual director is here." When no part is flagged, the text stays one sentence and converts, so `Sr.Silva` and `ficheiro.Txt` stay one token. The function words of the two parts do not add up: "O director in.Breaking news tonight about stuff happening." gives "O diretor in.Breaking news tonight about stuff happening."

Limits:

- An input with one foreign function word and no marker is Portuguese. A short input such as "director actual" or "El director" converts.
- An input of 3 or 4 words with one English function word and one token marker is English, as "The actual night." is. "Fado by night." and "Rock in Rio Lisboa." are flagged and stay as written.
- A foreign run that starts the sentence, or that has no capital letter ("viu the lord of the rings"), is not a run. Then the sentence decides as a whole, and a Portuguese sentence with few Portuguese function words stays as written.
- A title with less than two foreign function words or markers (Love Actually) converts with the sentence.
- A Portuguese token with two slashes (`acção/reacção/inacção`) or a dot before one to four letters (`p.ex.`) is a code span and stays as written.
- `detect()` reads the whole text. `convert()` reads each sentence and each run.
- A Spanish sentence with `ñ` or `ll` and few Spanish function words can score the same as Galician. Then `detect()` reports Galician.

Sources: [Lei 97/2021 (Diário da República)](https://files.dre.pt/1s/2021/12/25200/0000300004.pdf) · Lei 7/99 · [Língua mirandesa (Wikipedia)](https://pt.wikipedia.org/wiki/L%C3%ADngua_mirandesa) · [Reintegrationism (Wikipedia)](https://en.wikipedia.org/wiki/Reintegrationism)

---
[← Conversion features](features.md) · [Home](index.md) · [Data files →](data.md)
