import pytest

from desacordo_ortografico import convert_vocabulary

BR_PT = ("pt-BR", "pt-PT")
PT_BR = ("pt-PT", "pt-BR")

# An adjective with one form for both genders, before the noun, does not end the agreement chain.
ROWS = [
    ("A melhor guarda-redes do mundo.", PT_BR, "A melhor guarda-redes do mundo."),
    ("Os melhores guarda-redes.", PT_BR, "Os melhores goleiros."),
    ("O jovem guarda-redes caiu.", PT_BR, "O jovem goleiro caiu."),
    ("O melhor ecrã.", PT_BR, "A melhor tela."),
    ("Os melhores ônibus.", BR_PT, "Os melhores autocarros."),
    ("A melhor tela.", BR_PT, "O melhor ecrã."),
    ("As melhores telas.", BR_PT, "Os melhores ecrãs."),
    ("A pior tela.", BR_PT, "O pior ecrã."),
    ("As maiores telas.", BR_PT, "Os maiores ecrãs."),
    ("A grande tela.", BR_PT, "O grande ecrã."),
    ("As principais telas.", BR_PT, "Os principais ecrãs."),
    ("A excelente tela.", BR_PT, "O excelente ecrã."),
    ("A atual tela.", BR_PT, "O atual ecrã."),
    ("As actuais equipas.", PT_BR, "Os actuais times."),
    # what must not change
    ("A menor tela nova.", BR_PT, "O menor ecrã novo."),
    ("O jovem e a tela.", BR_PT, "O jovem e o ecrã."),
    ("Um jovem, uma tela.", BR_PT, "Um jovem, um ecrã."),
    ("Ela é melhor. A tela caiu.", BR_PT, "Ela é melhor. O ecrã caiu."),
    ("Vi melhor a tela.", BR_PT, "Vi melhor o ecrã."),
    ("O grande Tela Silva abriu.", BR_PT, "O grande Tela Silva abriu."),
]


@pytest.mark.parametrize("text, lects, expected", ROWS)
def test_adjective_before_noun(text, lects, expected):
    assert convert_vocabulary(text, *lects) == expected
