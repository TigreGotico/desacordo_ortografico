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

# A pair joined by "ou" or "nem" stays one chain when adjectives follow it.
PAIRS = [
    ("um ou outro grande time", BR_PT, "uma ou outra grande equipa"),
    ("nem uma nem outra grande tela", BR_PT, "nem um nem outro grande ecrã"),
    ("uma ou duas melhores telas", BR_PT, "um ou dois melhores ecrãs"),
    ("os dois ou três maiores times", BR_PT, "as duas ou três maiores equipas"),
    # an adjective with the other number than the noun is not an adjective of the noun
    ("Deu à jovem telas novas.", BR_PT, "Deu à jovem ecrãs novos."),
    ("Deu à jovem casas de banho.", PT_BR, "Deu à jovem banheiros."),
    ("As melhores casas de banho.", PT_BR, "Os melhores banheiros."),
    ("Uma das melhores casas de banho.", PT_BR, "Um dos melhores banheiros."),
    ("AS MAIORES TELAS.", BR_PT, "OS MAIORES ECRÃS."),
    ("DEU À JOVEM TELAS.", BR_PT, "DEU À JOVEM ECRÃS."),
    ("Deu às jovens tela nova.", BR_PT, "Deu às jovens ecrã novo."),
    ("Deu ao jovem ecrãs novos.", PT_BR, "Deu ao jovem telas novas."),
    ("Entregou à jovem geladeira", BR_PT, "Entregou ao jovem frigorífico"),
    ("As melhores guarda-redes", PT_BR, "As melhores guarda-redes"),
    ("melhores guarda-redes", PT_BR, "melhores goleiros"),
    # pedestre
    ("A jovem pedestre caiu.", BR_PT, "A jovem pedestre caiu."),
    ("Os melhores pedestres", BR_PT, "Os melhores peões"),
    ("ruas pedestres", BR_PT, "ruas peões"),
]


@pytest.mark.parametrize("text, lects, expected", PAIRS)
def test_pairs_and_number(text, lects, expected):
    assert convert_vocabulary(text, *lects) == expected
