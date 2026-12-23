# Sources

<!-- agent-hint
covers: the primary orthography texts that the rules cite, the paragraph that supports each conversion feature, the rules that no saved text supports, and the known errors of the Portal word lists
source: `desacordo_ortografico/rules/`, `desacordo_ortografico/convert.py`, `desacordo_ortografico/data/*.json`
generated: no
verify: python -c 'import re,sys; from desacordo_ortografico import FEATURES; t=open("docs/sources.md",encoding="utf-8").read(); k=re.findall(r"^\| ((?:`[a-z0-9-]+`(?:, )?)+)",t,re.M); n=set(re.findall(r"`([a-z0-9-]+)`"," ".join(k)))|set(re.findall(r"^- `([a-z0-9-]+)`:",t,re.M)); print("unknown:",sorted(n-FEATURES),"missing:",sorted(FEATURES-n)); sys.exit(n!=FEATURES)'
see: `orthographies.md`, `data.md`, `features.md`
note: a quote must stay verbatim. Compare it with the official text that its row names before you change it
-->

This page lists the official texts that the conversion rules rest on. For each conversion feature, it gives the paragraph that supports the rule and a short verbatim quote. The repository does not hold copies of the texts. A file name in the table below is the name of the saved copy that the citations in the code and the data use.

## The saved texts

| Text | File | Numbering used in the citations |
|---|---|---|
| Formulário Ortográfico of 1911 (Portugal) | `portal-formulario-ortografico-1911.html` | the 46 clauses, I to XLVI |
| Acordo Ortográfico of 1945 (Portugal): the Conclusões complementares of the Acordo of 1931 and the 51 Bases Analíticas | `portal-acordo-ortografico-1945.html` | Bases Analíticas 1 to 51, written as Base I to Base LI in the code |
| Decreto-Lei n.º 32/73 (Portugal) | `portal-acordo-ortografico-1945.html`, after the Bases Analíticas | Artigo único |
| Formulário Ortográfico of 1943 (Brazil) | `abl-formulario-ortografico-1943.html` | the sections 1 to 53. The accent rules are the rules 1.ª to 16.ª of section 43 |
| Lei n.º 5.765 of 1971 (Brazil) | `portal-acordo-ortografico-1943.html`, `lei-5765-1971-ortografia.wikitext` | Art. 1.º |
| Acordo Ortográfico of 1990 | `portal-acordo-ortografico-1990.html` (also `acordo-ortografico-1990-portal.md`, which the line numbers in `respell.py` point to) | Base I to Base XXI, with the numbered paragraphs 1.º, 2.º and the letters a), b) |
| Anexo II of the AO1990, the Nota Explicativa | `portal-acordo-ortografico-1990b.html` | the sections of the note |
| VOP criteria for the AO1990 | `portal-vop-crit1.html`, `portal-vop-crit2.html` | the sections of the criteria |
| Bases of the Acordo of 1931 (excerpt) | `acordo-ortografico-1931-bases-gutenberg31552-excerpt.txt` | the "Eliminar" list, 1.º to 5.º |

The word lists (the VOP of the Portal da Língua Portuguesa, the VOLP of the Academia Brasileira de Letras, the Pequeno Vocabulário of 1943) give the form of each word. The `source` field of each row in `data/spelling.json` and `data/volp_ao1990_br.json` names the list and the entry.

## The paragraph behind each feature

### Pre-1911 to 1911

| Feature | Text and paragraph | Quote |
|---|---|---|
| `1911-word-map` | the rows cite their own clause. For example, 1911 XV (comsigo -> consigo) | «No interior dos vocábulos é a nasalidade da vogal expressa por m antes de b, p, m, e por n em qualquer outra situação» |
| `1911-digraphs` | 1911 VI (ph, th, rh, ch) | «é eliminado o h dos grupos rh, th, ou outros quaisquer» and «O grupo ph será expresso por f» |
| `1911-digraphs` | 1911 I (y -> i) | «São proscritas de todas as palavras portuguesas, ou aportuguesadas, as letras k, w, y» |
| `1911-geminates` | 1911 VII | «Nenhuma consoante se duplicará no interior ou fim de vocábulo, senão quando a pronunciação assim o exija, o que só acontece com rr, ss, mm, nn» |
| `1911-accent-restore` | 1911 XXVI | «Todos os vocábulos cuja sílaba predominante seja a antepenúltima terão essa sílaba marcada com o competente acento escrito» |

The `1911-geminates` rule reduces `mm` and `nn` too. Clause VII keeps them where they are said (emmalar, ennegrecer), so the rule leaves a word that the word list holds (connosco, comummente).

### 1911 to 1945 and 1943

| Feature | Text and paragraph | Quote |
|---|---|---|
| `trema` | 1945 Base XXVII and AO1990 Base XIV 1.º | «O trema, sinal de diérese, é inteiramente suprimido em palavras portuguesas ou aportuguesadas» |
| `trema`, the derivative of a foreign name | AO1990 Base XIV 1.º Obs. | «Conserva-se, no entanto, o trema, de acordo com a Base I, 3º, em palavras derivadas de nomes próprios estrangeiros» |
| `oxytone-em` | 1911 XIV | «Os vocábulos terminados no ditongo em (equivalente a ẽi) receberão o acento circunflexo quando forem polissilabos com a última sílaba predominante» |
| `oxytone-em` | 1945 Base XIII | «amém (variação de ámen), armazém, convém, mantém» |
| `oxytone-em` | 1943, 43, 7.ª | «Marca-se com o acento agudo o e da terminação em ou en» |
| `grave-u` | 1911 XLVI | «fre qùente, a gùentar, ar gùir» |
| `grave-u` toward 1943 | 1943, 43, 12.ª | «Emprega-se o trema no u que se pronuncia depois de g ou q» |
| `initial-sc` | 1911 XI names the words | «É conservado o grupo inicial sc, das seguintes palavras e seus derivados e afins, em que o s é mudo: scena, sciência, scetro» |
| `initial-sc` | 1931 Bases, Eliminar 4.º | «O s do grupo inicial» (the excerpt writes «4.^o O s do grupo inicial: _ciência_, _ciática_») |
| `initial-sc` | 1943, 19 | «Elimina-se o s do grupo inicial sc» |
| `post-1911-word-map` | the rows cite their own clause | |
| `differential-1945` | 1945 Base XXII | «O emprego do acento circunflexo, para distinguir formas paroxítonas» |
| `differential-1945`, the hiatus ee and oo | 1945 Base XXI | «crêem, dêem, lêem, vêem» and «abençoo, condoo-me, enjoo, moo, remoo, voos» |

### The 1971 and 1973 accents

| Feature | Text and paragraph | Quote |
|---|---|---|
| `subtonic-grave` toward pt_1973 | Decreto-Lei n.º 32/73, Artigo único | «São eliminados da ortografia oficial portuguesa os acentos circunflexos e os acentos graves com que se assinalam as sílabas subtónicas dos vocábulos derivados com o sufixo mente e com os sufixos iniciados por z» |
| `subtonic-grave` toward br_1971 | Lei n.º 5.765, Art. 1.º | «o acento circunflexo e o grave com que se assinala a sílaba subtônica dos vocábulos derivados em que figura o sufixo» |
| `differential-1971` | Lei n.º 5.765, Art. 1.º | «o acento circunflexo diferencial na letra "e" e na letra "o" da sílaba tônica das palavras homógrafas de outras em que são abertas a letra "e" e a letra "o", exceção feita da forma "pôde"» |
| `differential-1971`, the word list | 1943, 43, 14.ª | «Emprega-se o acento circunflexo como diferencial» |
| `differential-1971`, the vocabulary list | ABL, [Pequeno Vocabulário Ortográfico](https://upload.wikimedia.org/wikipedia/commons/4/4d/Pequeno_Vocabul%C3%A1rio_Ortogr%C3%A1fico_da_L%C3%ADngua_Portuguesa_%281943%29.pdf), 1943, PDF p. 747 | «gôsto, s. m. Pl.: gostos (ô). / Cf. gosto, do v. gostar.» |

### The PT/BR divergence

| Feature | Text and paragraph | Quote |
|---|---|---|
| `base-iv` | AO1990 Base IV 1.º b) and c) | «b) Eliminam-se nos casos em que são invariavelmente mudos nas pronúncias cultas da língua» and «c) Conservam-se ou eliminam-se facultativamente» |
| `base-iv`, mpc and mpt | AO1990 Base IV 1.º d) | «o m passa a n, escrevendo-se, respetivamente, nc, nç e nt» |
| `nasal-vowel` | AO1990 Base XI 3.º, Base IX 2.º Obs., Base VIII 1.º a) Obs. | «conforme o seu timbre é, respetivamente, aberto ou fechado nas pronúncias cultas da língua: académico/acadêmico, anatómico/anatômico» |
| `ptbr-divergence` | AO1990 Base IV 2.º for amnistia and indemnização. No saved text for the other rows | «o m da sequência mn, em amnistia, amnistiar, indemne, indemnidade, indemnizar» |

### The AO1990 rules

| Feature | Text and paragraph | Quote |
|---|---|---|
| `ao-map-consonant`, `silent-cp` | AO1990 Base IV 1.º | «ora se conservam, ora se eliminam» |
| `ao-map-diacritic`, `differential` | AO1990 Base IX 9.º | «Prescinde-se, quer do acento agudo, quer do circunflexo, para distinguir palavras paroxítonas» |
| `differential`, the kept pôr | AO1990 Base VIII 3.º | «Excetua-se a forma verbal pôr, para a distinguir da preposição por» |
| `differential`, the kept pôde | AO1990 Base IX 6.º a) | «Obrigatoriamente, pôde» |
| `ao-map-trema` | AO1990 Base XIV 1.º | «O trema, sinal de diérese, é inteiramente suprimido» |
| `ao-map-join`, `prefix-rs` | AO1990 Base XVI 2.º a) | «Nas formações em que o prefixo ou falso prefixo termina em vogal e o segundo elemento começa por r ou s, devendo estas consoantes duplicar-se» |
| `prefix-rs`, a different vowel | AO1990 Base XVI 2.º b) | «Nas formações em que o prefixo ou pseudoprefixo termina em vogal e o segundo elemento começa por vogal diferente» |
| `prefix-rs`, co- | AO1990 Base XVI 1.º b) Obs. | «Nas formações com o prefixo co-, este aglutina-se em geral com o segundo elemento mesmo quando iniciado por o» |
| `ao-map-locution` | AO1990 Base XV 6.º | «cão de guarda, fim de semana, sala de jantar» |
| `hyphen-lexical` | AO1990 Base XV 1.º Obs. | «Certos compostos, em relação aos quais se perdeu, em certa medida, a noção de composição, grafam-se aglutinadamente: girassol, madressilva, mandachuva» |
| `hyphen-lexical`, haver de | AO1990 Base XVII 2.º | «Não se emprega o hífen nas ligações da preposição de às formas monossilábicas do presente do indicativo do verbo haver» |
| `diphthong-accent` | AO1990 Base IX 3.º | «Não se acentuam graficamente os ditongos representados por ei e oi da sílaba tónica/tônica das palavras paroxítonas» |
| `hiatus-accent`, êem | AO1990 Base IX 7.º | «Prescinde-se de acento circunflexo nas formas verbais paroxítonas que contêm um e tónico/tônico oral fechado em hiato com a terminação -em» |
| `hiatus-accent`, ôo | AO1990 Base IX 8.º | «Prescinde-se igualmente do acento circunflexo para assinalar a vogal tónica/tonica fechada com a grafia o em palavras paroxítonas» |
| `gu-qu-accent` | AO1990 Base X 7.º | «Os verbos arguir e redarguir prescindem do acento agudo na vogal tónica/tônica grafada u nas formas rizotónicas/rizotônicas» |
| `months` | AO1990 Base XIX 1.º b) | «Nos nomes dos dias, meses, estações do ano: segunda-feira; outubro; primavera» |
| `volp` | the VOLP entry of each row | |
| the -ámos forms of -ar verbs | 1945 Base XVII and AO1990 Base IX 4.º | «É facultativo assinalar com acento agudo as formas verbais de pretérito perfeito do indicativo, do tipo amámos, louvámos» |
| names keep their spelling | AO1990 Base XXI | «Para ressalva de direitos, cada qual poderá manter a escrita» |

## Rules that no saved text supports

These rules rest on the word lists or on counts, not on a paragraph of an official text:

- `ptbr-divergence`: the pairs connosco/conosco, comummente/comumente, quotidiano/cotidiano, registo/registro and húmido/úmido. No saved official text names them.
- `1911-accent-restore` chooses the accent of a bare form by the word list and by the word before it. Clause XXVI of 1911 gives the accent, but no text gives the choice between homographs.
- `volp`, `ao-map-*` and the word maps take each form from a vocabulary. The `source` field of the row names the entry.

## Errors in the Portal word list

The Portal da Língua Portuguesa list "Vocabulário de Mudança" (`portal-novoacordo-pe-n.html`, `portal-novoacordo-pb-n.html`, `portal-novoacordo-all-n.html`) gives «neo-republicano neorepublicano». AO1990 Base XVI 2.º a) doubles the r after a prefix that ends in a vowel: «Nas formações em que o prefixo ou falso prefixo termina em vogal e o segundo elemento começa por r ou s, devendo estas consoantes duplicar-se, prática aliás já generalizada em palavras deste tipo pertencentes aos domínios científico e técnico. Assim: antirreligioso, antissemita, contrarregra». The same list gives «neo-republicanismo neorrepublicanismo». So `desacordo_ortografico` writes neorrepublicano, and does not copy the list.

---
[← Data files](data.md) · [Home](index.md) · [Portal benchmark →](portal_benchmark.md)
