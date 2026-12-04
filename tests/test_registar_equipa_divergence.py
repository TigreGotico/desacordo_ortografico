"""The registr- family and the noun equipe/equipa convert between ao1990-br and ao1990-pt.

Priberam, *registrar*: "Grafia em Portugal: registar."; *registar*: "Grafia no Brasil:
registrar." Priberam, *equipe*: "Grafia em Portugal: equipa."; *equipa*: "Grafia no Brasil:
equipe." Aulete, *equipe*: "Var. lus.: equipa."

*equipe* and *equipa* are also forms of the verb *equipar* in both norms, so the noun rule
needs a word before the token: a determiner, a possessive, a preposition or a contraction.
"Quero que ele equipe o carro" keeps the verb.
"""
import pytest

from desacordo_ortografico import convert

PT = "ao1990-pt"
BR = "ao1990-br"


@pytest.mark.parametrize("br, pt", [
    ("registrar", "registar"),
    ("registrou", "registou"),
    ("registrado", "registado"),
    ("registrada", "registada"),
    ("registrando", "registando"),
    ("registram", "registam"),
    ("registrei", "registei"),
    ("registradora", "registadora"),
    ("registrador", "registador"),
    ("Registrou", "Registou"),
    ("registração", "registação"),
    ("registrável", "registável"),
    ("registros", "registos"),
    ("registro", "registo"),
    ("O registro civil", "O registo civil"),
    ("úmida", "húmida"),
    ("úmidas", "húmidas"),
    ("úmidos", "húmidos"),
    ("A equipe ganhou.", "A equipa ganhou."),
    ("As equipes ganharam.", "As equipas ganharam."),
    ("a nossa equipe", "a nossa equipa"),
    ("em equipe", "em equipa"),
    ("trabalho de equipe", "trabalho de equipa"),
])
def test_br_to_pt(br, pt):
    assert convert(br, BR, PT) == pt


@pytest.mark.parametrize("pt, br", [
    ("registar", "registrar"),
    ("registou", "registrou"),
    ("registado", "registrado"),
    ("registada", "registrada"),
    ("registando", "registrando"),
    ("registam", "registram"),
    ("registei", "registrei"),
    ("registadora", "registradora"),
    ("registador", "registrador"),
    ("Registou", "Registrou"),
    ("registação", "registração"),
    ("registos", "registros"),
    ("registo", "registro"),
    ("O registo civil", "O registro civil"),
    ("húmida", "úmida"),
    ("húmidas", "úmidas"),
    ("húmidos", "úmidos"),
    ("A equipa ganhou.", "A equipe ganhou."),
    ("As equipas ganharam.", "As equipes ganharam."),
    ("a nossa equipa", "a nossa equipe"),
    ("em equipa", "em equipe"),
    ("trabalho de equipa", "trabalho de equipe"),
])
def test_pt_to_br(pt, br):
    assert convert(pt, PT, BR) == br


@pytest.mark.parametrize("text", [
    "Quero que ele equipe o carro.",
    "Espero que eles equipem a sala.",
    "registo",
    "magistrado",
    "ministro",
    "administrar",
])
def test_br_to_pt_unchanged(text):
    assert convert(text, BR, PT) == text


@pytest.mark.parametrize("text", [
    "Ele equipa o carro.",
    "A empresa equipa os carros.",
    "Eles equipam a sala.",
    "Quero que tu equipes o carro.",
    "resistir",
    "assistir",
    "registro",
])
def test_pt_to_br_unchanged(text):
    assert convert(text, PT, BR) == text
