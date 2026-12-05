import pytest

from desacordo_ortografico import convert_vocabulary
from desacordo_ortografico.vocabulary import _plural

# Issue #212: a sentence-initial word directly followed by a capitalised word is part of a name.
NAME_ROWS = [
    ("Tela Silva abriu a porta.", "pt-BR", "pt-PT", "Tela Silva abriu a porta."),
    ("Time Warner comprou a empresa.", "pt-BR", "pt-PT", "Time Warner comprou a empresa."),
    ("Ônibus Silva chegou.", "pt-BR", "pt-PT", "Ônibus Silva chegou."),
    ("Ecrã Silva abriu a porta.", "pt-PT", "pt-BR", "Ecrã Silva abriu a porta."),
]

# A sentence-initial pair word still converts when no capitalised word follows it.
NAME_KEEP_ROWS = [
    ("Tela quebrada não tem conserto.", "pt-BR", "pt-PT", "Ecrã quebrada não tem conserto."),
    ("Ônibus chega às oito.", "pt-BR", "pt-PT", "Autocarro chega às oito."),
    ("Tela. Silva chegou.", "pt-BR", "pt-PT", "Ecrã. Silva chegou."),
    ("Tela e Silva chegaram.", "pt-BR", "pt-PT", "Ecrã e Silva chegaram."),
    ("TELA SILVA abriu a porta.", "pt-BR", "pt-PT", "ECRÃ SILVA abriu a porta."),
]

# Issue #210: a cardinal numeral without gender does not stop the agreement chain.
NUMERAL_ROWS = [
    ("Os três times chegaram.", "pt-BR", "pt-PT", "As três equipas chegaram."),
    ("Os meus quatro times", "pt-BR", "pt-PT", "As minhas quatro equipas"),
    ("Todas as cinco telas", "pt-BR", "pt-PT", "Todos os cinco ecrãs"),
    ("As 3 telas", "pt-BR", "pt-PT", "Os 3 ecrãs"),
    ("Três dos times", "pt-BR", "pt-PT", "Três das equipas"),
    ("Vi três times.", "pt-BR", "pt-PT", "Vi três equipas."),
    ("As três equipas chegaram.", "pt-PT", "pt-BR", "Os três times chegaram."),
    ("Todos os cinco ecrãs", "pt-PT", "pt-BR", "Todas as cinco telas"),
    ("Os 3 ecrãs", "pt-PT", "pt-BR", "As 3 telas"),
    ("Três das equipas", "pt-PT", "pt-BR", "Três dos times"),
    ("Vi três equipas.", "pt-PT", "pt-BR", "Vi três times."),
]

# Issue #210: "num" and "dum" are contractions of "em" and "de" with "um", and they head a partitive.
CONTRACTION_ROWS = [
    ("Num dos times.", "pt-BR", "pt-PT", "Numa das equipas."),
    ("Numa das telas.", "pt-BR", "pt-PT", "Num dos ecrãs."),
    ("Dum dos times", "pt-BR", "pt-PT", "Duma das equipas"),
    ("Numa das equipas.", "pt-PT", "pt-BR", "Num dos times."),
    ("Num dos ecrãs.", "pt-PT", "pt-BR", "Numa das telas."),
    ("Duma das equipas", "pt-PT", "pt-BR", "Dum dos times"),
    ("Nenhum dos times.", "pt-BR", "pt-PT", "Nenhuma das equipas."),
]

# Plurals in -l: -al, -el (with and without an accent), -ol and -ul.
PLURAL_ROWS = [
    ("Comprei dois celulares.", "pt-BR", "pt-PT", "Comprei dois telemóveis."),
    ("Os celulares novos", "pt-BR", "pt-PT", "Os telemóveis novos"),
    ("Os telemóveis novos", "pt-PT", "pt-BR", "Os celulares novos"),
]

ROWS = NAME_ROWS + NAME_KEEP_ROWS + NUMERAL_ROWS + CONTRACTION_ROWS + PLURAL_ROWS


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_rows(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_second_pass_changes_nothing(text, source, target, expected):
    once = convert_vocabulary(text, source, target)
    assert convert_vocabulary(once, source, target) == once


@pytest.mark.parametrize("word, plural", [
    ("telemóvel", "telemóveis"),
    ("papel", "papéis"),
    ("lençol", "lençóis"),
    ("azul", "azuis"),
    ("animal", "animais"),
    ("barril", None),
    ("fácil", None),
])
def test_plural_of_l_words(word, plural):
    assert _plural(word) == plural


@pytest.mark.xfail(strict=True, reason="Issue #210: a coordinated pair after an article drops the article")
def test_coordinated_pair_after_article():
    assert convert_vocabulary("Vi a mesma ou outra tela.", "pt-BR", "pt-PT") == "Vi o mesmo ou outro ecrã."
