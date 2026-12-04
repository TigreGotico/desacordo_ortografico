import pytest

from desacordo_ortografico import convert_vocabulary

# Issue #210: a word before the article of the next noun phrase is not part of the chain.
ISSUE_ROWS = [
    ("Uma comprou a tela e a outra a geladeira.", "pt-BR", "pt-PT", "Uma comprou o ecrã e a outra o frigorífico."),
    ("Às duas a tela desliga.", "pt-BR", "pt-PT", "Às duas o ecrã desliga."),
    ("Pegue uma a uma as telas.", "pt-BR", "pt-PT", "Pegue uma a uma os ecrãs."),
    ("Ela própria a tela consertou.", "pt-BR", "pt-PT", "Ela própria o ecrã consertou."),
    ("Foram todas a tela ver.", "pt-BR", "pt-PT", "Foram todas o ecrã ver."),
    ("Nem uma nem outra tela.", "pt-BR", "pt-PT", "Nem um nem outro ecrã."),
    ("Um ou outro time.", "pt-BR", "pt-PT", "Uma ou outra equipa."),
]

BOUNDARY_ROWS = [
    ("A outra a tela limpou.", "pt-BR", "pt-PT", "A outra o ecrã limpou."),
    ("Eles próprios a tela partiram.", "pt-BR", "pt-PT", "Eles próprios o ecrã partiram."),
    ("Todos a tela viram.", "pt-BR", "pt-PT", "Todos o ecrã viram."),
    ("Às três a tela apaga.", "pt-BR", "pt-PT", "Às três o ecrã apaga."),
    ("Dei a uma a tela e a outra o time.", "pt-BR", "pt-PT", "Dei a uma o ecrã e a outra a equipa."),
]

# Chains that keep working, including the number and gender checks for "todo" and "ambos".
KEEP_ROWS = [
    ("Ambos os times ganharam.", "pt-BR", "pt-PT", "Ambas as equipas ganharam."),
    ("Todas as telas e todo o time.", "pt-BR", "pt-PT", "Todos os ecrãs e toda a equipa."),
    ("Nenhum dos times marcou.", "pt-BR", "pt-PT", "Nenhuma das equipas marcou."),
    ("A minha outra tela.", "pt-BR", "pt-PT", "O meu outro ecrã."),
    ("Os meus dois times.", "pt-BR", "pt-PT", "As minhas duas equipas."),
]

# The same boundary rules run in the pt-PT to pt-BR direction.
REVERSE_ROWS = [
    ("Nem um nem outro ecrã.", "pt-PT", "pt-BR", "Nem uma nem outra tela."),
    ("Uma ou outra equipa.", "pt-PT", "pt-BR", "Um ou outro time."),
    ("Ambas as equipas ganharam.", "pt-PT", "pt-BR", "Ambos os times ganharam."),
    ("Todos o ecrã viram.", "pt-PT", "pt-BR", "Todos a tela viram."),
    ("Dei a uma o ecrã e a outra a equipa.", "pt-PT", "pt-BR", "Dei a uma a tela e a outra o time."),
]

ROWS = ISSUE_ROWS + BOUNDARY_ROWS + KEEP_ROWS + REVERSE_ROWS


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_chain_boundary_rows(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_second_pass_changes_nothing(text, source, target, expected):
    once = convert_vocabulary(text, source, target)
    assert convert_vocabulary(once, source, target) == once


@pytest.mark.parametrize("br, pt", [
    ("Todas essas telas.", "Todos esses ecrãs."),
    ("Todos esses times.", "Todas essas equipas."),
    ("Toda essa tela.", "Todo esse ecrã."),
    ("Todos aqueles times.", "Todas aquelas equipas."),
    ("Uma dessas telas.", "Um desses ecrãs."),
    ("Um desses times.", "Uma dessas equipas."),
    ("Nenhuma destas telas.", "Nenhum destes ecrãs."),
    ("Algumas daquelas telas.", "Alguns daqueles ecrãs."),
    ("Cada uma dessas telas.", "Cada um desses ecrãs."),
    ("Muitas dessas telas.", "Muitos desses ecrãs."),
])
def test_chain_before_a_demonstrative(br, pt):
    assert convert_vocabulary(br, "pt-BR", "pt-PT") == pt
    assert convert_vocabulary(pt, "pt-PT", "pt-BR") == br
