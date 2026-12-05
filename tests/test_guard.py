import pytest

from desacordo_ortografico import detect, detect_sister
from desacordo_ortografico.detect import Orthography
from desacordo_ortografico.guard import NotPortuguese


class TestSisterLanguages:
    @pytest.mark.parametrize(
        "text,lang",
        [
            ("umha cançom", "gl"),
            ("nom hai nengumha relaçom", "gl"),
            ("l mirandés ye ua lhéngua", "mwl"),
            ("you falo la lhéngua mirandesa", "mwl"),
            ("oh irmõih ehtá na bê labá", "oki-barranquenho"),
            ("e'hcrebê un poema en barranquenhu", "oki-barranquenho"),
        ],
    )
    def test_flagged(self, text, lang):
        r = detect(text)
        assert isinstance(r, NotPortuguese)
        assert r.lang == lang
        assert r.convertible is False
        assert r.is_portuguese is False

    def test_status_is_reported(self):
        r = detect_sister("oh irmõih ehtá na bê labá")
        assert "Lei n. 97/2021" in r.status


class TestPortugueseNotFlagged:
    @pytest.mark.parametrize(
        "text",
        [
            "o gato preto subiu ao telhado",
            "a ação direta é ótima",
            "o facto é que está tudo bem",
            "pharmacia e theatro antigos",
            "uma menina com meia azul",  # 'meia' must not trip the Galician/accent markers
            "ninguém respondeu à pergunta",
            "ele deu-lhe a chave de casa",       # enclitic -lhe must not look like Mirandese lh-
            "a idéia do vôo deu-lhe alegria",    # enclitic -lhe inside pre-AO90 BR text
            "disse-lhes que partíamos cedo",
        ],
    )
    def test_not_sister(self, text):
        assert detect_sister(text) is None
        assert isinstance(detect(text), Orthography)


# issue 226: one English word or one name in a short Portuguese text
SHORT_PORTUGUESE = [
    "O director, my love.",
    "O niño actua.",
    "Peña adoptou.",
    "Señor director.",
    "O Núñez chegou.",
    "O Muñoz respondeu.",
    "O El Niño chegou.",
    "A señora Peña.",
]


@pytest.mark.parametrize("text", SHORT_PORTUGUESE)
def test_short_portuguese_with_one_foreign_word(text):
    assert isinstance(detect(text), Orthography)


# convert() keeps these as written too: one English function word and one token marker in
# 3 or 4 words is the evidence of "The actual night." and "My director."
@pytest.mark.xfail(strict=True, reason="issue 226: needs evidence beyond function words and markers")
@pytest.mark.parametrize("text", ["Lisboa by night.", "Fado by night.", "Rock in Rio Lisboa.", "Fado my way."])
def test_short_portuguese_with_english_phrase(text):
    assert isinstance(detect(text), Orthography)


FOREIGN = [(s, "gl") for s in (
    "A muller vella colle a galiña no curral.",
    "Moita xente vella vive na aldea.",
    "Na miña aldea hai moita xente.",
    "Nom hai nengumha soluçom para isto.",
    "Umha naçom livre nom tem medo.",
    "A relaçom entre as duas naçons é boa.",
    "Eu nom sei se a xente vai vir.",
    "Esa muller leva o neno ao colexio mañá.",
    "Os galegos falan moito coa xente.",
    "Onte choveu moito na montaña.",
)] + [(s, "es") for s in (
    "El niño juega con los perros.",
    "Los perros están en el parque.",
    "Mi hermana vive con sus padres.",
    "Ella fue a la tienda ayer.",
    "Hay muchas personas en la plaza.",
    "Ellos trabajan mucho pero ganan poco.",
    "La comida es muy buena hoy.",
    "Nosotros vamos al cine el sábado.",
    "Usted tiene que firmar los documentos.",
    "Cuando llegó el tren ya era tarde.",
)] + [(s, "en") for s in (
    "The cat is sleeping on the sofa.",
    "She has been working here for years.",
    "My brother and his wife live in Boston.",
    "It was raining all day in the city.",
    "They have not seen the film yet.",
    "There is a problem with the engine.",
    "He said that the meeting was cancelled.",
    "Her house is near the old church.",
    "I think it could rain later tonight.",
    "We met at the station in the morning.",
)]


@pytest.mark.parametrize("text,lang", FOREIGN)
def test_foreign_sentence_flagged(text, lang):
    assert detect(text).lang == lang


@pytest.mark.parametrize("text, lang", [
    ("Lhéngua mirandesa.", "mwl"),
    ("You nun sei.", "mwl"),
    ("Lhibro de l'eiscola.", "mwl"),
    ("BÓS TENEDES REZON, L DIRETOR DIXO QUE SI.", "mwl"),
    ("A naçom galega.", "gl"),
    ("Umha casa nova.", "gl"),
    ("MAÑÁ CHOVE MOITO NA CIDADE.", "gl"),
    ("A MULLER VELLA COLLE A GALIÑA.", "gl"),
])
def test_short_or_capital_sister_text_is_flagged(text, lang):
    assert detect_sister(text).lang == lang


@pytest.mark.parametrize("text", [
    "O senhor Peña e a senhora Muñoz chegaram.",
    "A Llansol e o Llosa escreveram.",
    "O SENHOR PEÑA CHEGOU.",
])
def test_names_with_a_letter_marker_are_not_evidence(text):
    assert detect_sister(text) is None
