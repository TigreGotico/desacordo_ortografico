"""English, Spanish and code spans stay unchanged; Portuguese text converts as before (#177).

Each English and Spanish sentence holds a word that the converter rewrites when it reads
the text as Portuguese. The Portuguese controls hold the output of the converter before the
guard existed.
"""
import gc
import unicodedata
import weakref

import pytest

from desacordo_ortografico import NotPortuguese, convert, detect
from desacordo_ortografico.guard import portuguese_spans
from desacordo_ortografico.lexicon import Lexicon

ENGLISH = [
    "The actual director of the factory",
    "The director is in the office today",
    "This is the actual result of the test",
    "The director and the actor were at the party",
    "We need to act on the actual data",
    "The actual cost of the project was high",
    "Our director has signed the contract",
    "The actor and the director are here",
    "The director of the film was there",
    "Which actor won the award this year",
    "The actual problem is with the code",
    "The director of sales is on leave",
    "His director said that the actual date is wrong",
    "Our actual goal is to grow",
    "She was the director of the school",
    "This is not the actual version of the file",
    "The project director will be here at noon",
    "You can see the actual numbers in the report",
    "The collective of artists has a new director",
    "The director of the museum is a friend of mine",
]

SPANISH = [
    "El director actual de la sección",
    "El director de la escuela es muy amable",
    "La fecha actual no es correcta",
    "El acto de la ceremonia fue largo",
    "El acto oficial empieza a las ocho",
    "El director del museo está en la oficina",
    "La situación actual es muy difícil",
    "Los directores de las empresas se reunieron",
    "Fue un resultado óptimo para el equipo",
    "El director y el actor hablaron con la prensa",
    "Hay un acto público en la plaza",
    "Es la copia exacta del documento",
    "La dirección actual del director es otra",
    "El actual presidente del club habló ayer",
    "Las elecciones del director son en mayo",
    "Una respuesta exacta y un resultado óptimo",
    "El director general de la compañía dimitió",
    "La sección del director es la mejor",
    "El acto final de la obra fue el mejor",
    "La directora actual de la biblioteca es mi tía",
]

PORTUGUESE = [
    ('O director da escola chegou cedo.', 'O diretor da escola chegou cedo.'),
    ('A acção decorreu como estava previsto.', 'A ação decorreu como estava previsto.'),
    ('Foi um resultado óptimo para a equipa.', 'Foi um resultado ótimo para a equipa.'),
    ('O baptismo da criança foi no domingo.', 'O batismo da criança foi no domingo.'),
    ('O comboio eléctrico parte às oito.', 'O comboio elétrico parte às oito.'),
    ('O ar estava húmido e quente.', 'O ar estava húmido e quente.'),
    ('Que acto tão bonito de se ver!', 'Que ato tão bonito de se ver!'),
    ('Para o director, a situação actual é grave.', 'Para o diretor, a situação atual é grave.'),
    ('Como se diz isto em inglês?', 'Como se diz isto em inglês?'),
    ('Ele me disse que o projecto estava atrasado.', 'Ele me disse que o projeto estava atrasado.'),
    ('O sector da saúde precisa de mais médicos.', 'O sector da saúde precisa de mais médicos.'),
    ('A direcção do jornal mudou de opinião.', 'A direção do jornal mudou de opinião.'),
    ('Não há nada de exacto nesse relatório.', 'Não há nada de exato nesse relatório.'),
    ('O objecto caiu da mesa para o chão.', 'O objeto caiu da mesa para o chão.'),
    ('A selecção nacional ganhou o jogo.', 'A seleção nacional ganhou o jogo.'),
    ('O arquitecto desenhou uma casa moderna.', 'O arquiteto desenhou uma casa moderna.'),
    ('O espectador aplaudiu no fim do espectáculo.', 'O espectador aplaudiu no fim do espetáculo.'),
    ('A colecção de selos do meu avô é enorme.', 'A coleção de selos do meu avô é enorme.'),
    ('O actor recebeu um prémio no festival.', 'O ator recebeu um prémio no festival.'),
    ('Os factos não mentem, disse o advogado.', 'Os factos não mentem, disse o advogado.'),
    ('A correcção dos exames demora uma semana.', 'A correção dos exames demora uma semana.'),
    ('No Verão vamos para a praia com a família.', 'No verão vamos para a praia com a família.'),
    ('A Maria de la Salete é a nova directora.', 'A Maria de la Salete é a nova diretora.'),
    ('O contacto com o cliente foi adiado.', 'O contacto com o cliente foi adiado.'),
    ('A protecção das florestas é urgente.', 'A proteção das florestas é urgente.'),
    ('Ele adoptou um cão abandonado.', 'Ele adotou um cão abandonado.'),
    ('A recepção do hotel fica no rés-do-chão.', 'A receção do hotel fica no rés do chão.'),
    ('O carácter dele é muito forte.', 'O carácter dele é muito forte.'),
    ('Se chover, a excursão é cancelada.', 'Se chover, a excursão é cancelada.'),
    ('O óptimo é inimigo do bom.', 'O ótimo é inimigo do bom.'),
    ('O director do software fez o download.', 'O diretor do software fez o download.'),
    ('A infecção passou ao fim de três dias.', 'A infeção passou ao fim de três dias.'),
    ('O aspecto da cidade mudou muito.', 'O aspeto da cidade mudou muito.'),
    ('A tecnologia eléctrica avança depressa.', 'A tecnologia elétrica avança depressa.'),
    ('Na reunião, o inspector fez a inspecção.', 'Na reunião, o inspetor fez a inspeção.'),
    ('O efectivo da empresa cresceu este ano.', 'O efetivo da empresa cresceu este ano.'),
    ('Uma lição de vida para todos nós.', 'Uma lição de vida para todos nós.'),
    ('O projecto foi aprovado pela câmara municipal.', 'O projeto foi aprovado pela câmara municipal.'),
    ('A secção de desporto do jornal é a melhor.', 'A secção de desporto do jornal é a melhor.'),
    ('O director actual não aceitou a proposta.', 'O diretor atual não aceitou a proposta.'),
]

SHORT = [("director actual", "diretor atual"), ("acção", "ação"), ("Óptimo!", "Ótimo!")]

CODE = [
    "corre `director.actual()` agora",
    "abre https://exemplo.pt/director/actual",
    "o ficheiro acto_director.py",
]


@pytest.mark.parametrize("text", ENGLISH + SPANISH)
def test_foreign_sentence_unchanged(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


@pytest.mark.parametrize("text,expected", PORTUGUESE + SHORT)
def test_portuguese_converts_as_before(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


def test_mixed_text_converts_only_the_portuguese_sentence():
    text = "O director actual chegou. The actual director stayed at home."
    assert convert(text, "pt_1945", "ao1990-pt") == (
        "O diretor atual chegou. The actual director stayed at home.")


@pytest.mark.parametrize("text", CODE)
def test_code_span_unchanged(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


def test_code_span_keeps_the_rest_of_the_sentence_converting():
    assert convert("o director corre `acto.py` agora", "pt_1945", "ao1990-pt") == (
        "o diretor corre `acto.py` agora")


@pytest.mark.parametrize("text,lang", [(ENGLISH[0], "en"), (SPANISH[0], "es"),
                                       (ENGLISH[12], "en"), (SPANISH[2], "es")])
def test_detect_flags_foreign_text(text, lang):
    result = detect(text)
    assert isinstance(result, NotPortuguese)
    assert result.lang == lang


@pytest.mark.parametrize("text,_expected", PORTUGUESE)
def test_detect_keeps_portuguese(text, _expected):
    assert not isinstance(detect(text), NotPortuguese)


# one slash between words, an e-mail address, a date and a fraction convert as before
SLASHES = [
    ("acção/reacção", "ação/reação"),
    ("director/directora", "diretor/diretora"),
    ("e/ou", "e/ou"),
    ("sim/não", "sim/não"),
    ("o/a director/a", "o/a diretor/a"),
    ("escreva a joao@exemplo.pt hoje", "escreva a joao@exemplo.pt hoje"),
    ("em 12/05/1998", "em 12/05/1998"),
    ("1/2 do director", "1/2 do diretor"),
]


@pytest.mark.parametrize("text,expected", SLASHES)
def test_slash_is_not_code(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


def _tags(text, **tagged):
    return [(w, tagged.get(w.lower(), "X")) for w in text.replace(".", " .").split()]


def test_each_sentence_gets_its_own_tags():
    first, english, last = ("Estudou historia ontem.", "The actual director stayed at home.",
                            "Estudou pratica ontem.")
    text = f"{first} {english} {last}"
    alone = [convert(s, "etymological", "pt_1973", pos_tags=_tags(s, historia="NOUN", pratica="NOUN"))
             for s in (first, last)]
    assert alone == ["Estudou história ontem.", "Estudou prática ontem."]
    tags = _tags(text, historia="NOUN", pratica="NOUN")
    assert convert(text, "etymological", "pt_1973", pos_tags=tags) == f"{alone[0]} {english} {alone[1]}"


def test_tags_around_a_code_span():
    text = "Estudou a `acto.py` e depois pratica ontem."
    tags = _tags(text, pratica="NOUN")
    assert convert(text, "etymological", "pt_1973", pos_tags=tags) == (
        "Estudou a `acto.py` e depois prática ontem.")


# one name or title with ñ or "you" in a Portuguese sentence does not stop the conversion;
# the expected values are the output of the converter before the guard existed
NAMES = [
    ('O avançado Darwin Núñez marcou na direcção da baliza.', 'O avançado Darwin Núñez marcou na direção da baliza.'),
    ('O fenómeno El Niño vai afectar o clima actual.', 'O fenómeno El Niño vai afetar o clima atual.'),
    ('O inspector Peña investigou o caso.', 'O inspetor Peña investigou o caso.'),
    ('A selecção de España perdeu o jogo.', 'A seleção de España perdeu o jogo.'),
    ('O director Alejandro González Iñárritu ganhou o óscar.', 'O diretor Alejandro González Iñárritu ganhou o óscar.'),
    ('O director cantou Love You no concerto.', 'O diretor cantou Love You no concerto.'),
    ('O actor disse I love you ao público.', 'O ator disse I love you ao público.'),
    ('Correcto, disse o seleccionador Peñarol.', 'Correto, disse o selecionador Peñarol.'),
    ('O director leu Cien años de soledad.', 'O diretor leu Cien años de soledad.'),
    ('A colecção inclui Cien años de soledad.', 'A coleção inclui Cien años de soledad.'),
    ('O actor recitou Cien años de soledad no baptismo.', 'O ator recitou Cien años de soledad no batismo.'),
    ('Cien años de soledad é um romance óptimo e exacto.', 'Cien años de soledad é um romance ótimo e exato.'),
    ('O senhor Peña e a senhora Muñoz chegaram à direcção.', 'O senhor Peña e a senhora Muñoz chegaram à direção.'),
]


@pytest.mark.parametrize("text,expected", NAMES)
def test_one_foreign_name_keeps_the_sentence_converting(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


def test_no_space_after_the_full_stop_ends_a_foreign_sentence():
    # issue 222 row 3
    text = "O director.The actual director is here."
    assert convert(text, "pt_1945", "ao1990-pt") == "O diretor.The actual director is here."


# a full stop with no space and no foreign sentence after it: the output of the converter
# before the change
GLUED = [
    ("O Sr.Silva é o director.", "O Sr.Silva é o diretor."),
    ("O director.Depois saiu.", "O diretor.Depois saiu."),
    ("Abre o ficheiro.Txt do director.", "Abre o ficheiro.Txt do diretor."),
    ("O ficheiro acto.Txt ficou.", "O ficheiro acto.Txt ficou."),
    ("A taxa é 3.5 por cento no sector.", "A taxa é 3.5 por cento no sector."),
    ("Escreva a Joao.Silva@exemplo.pt hoje.", "Escreva a Joao.Silva@exemplo.pt hoje."),
    ("Veja www.Exemplo.pt/director agora.", "Veja www.Exemplo.pt/director agora."),
    ("O Dr.Costa, director do S.Jorge, chegou.", "O Dr.Costa, diretor do S.Jorge, chegou."),
    ("Ver p.ex. o objecto.", "Ver p.ex. o objeto."),
]


@pytest.mark.parametrize("text,expected", GLUED)
def test_full_stop_with_no_space_keeps_portuguese_output(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


# issue 226 row 3: the function words of two parts do not add up
@pytest.mark.parametrize("text,expected", [
    ("O director in.Breaking news tonight about stuff happening.",
     "O diretor in.Breaking news tonight about stuff happening."),
    ("fim.Depois o director.", "fim.Depois o diretor."),
    ("etc.O director", "etc.O diretor"),
])
def test_glued_parts_decide_alone(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


# issue 222 row 2: one function word and one spelling that no Portuguese word holds
@pytest.mark.parametrize("text", [
    "El director llegó tarde.",
    "My director.",
    "La dirección actual.",
    "The actual night.",
    "Which director?",
])
def test_short_foreign_sentence_unchanged(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text


# one foreign name or loanword in a Portuguese sentence: the output before the change
LOANS = [
    ("O Smith chegou.", "O Smith chegou."),
    ("Comprei um whisky.", "Comprei um whisky."),
    ("A Catherine é directora.", "A Catherine é diretora."),
    ("O director bebeu whisky.", "O diretor bebeu whisky."),
    ("O Smith é o director actual.", "O Smith é o diretor atual."),
    ("O Kennedy foi um actor.", "O Kennedy foi um ator."),
    ("O Lloyd é o director.", "O Lloyd é o diretor."),
    ("O director gosta de rock.", "O diretor gosta de rock."),
    ("O actor fez o check-in.", "O ator fez o check-in."),
    ("A Muñoz é a directora.", "A Muñoz é a diretora."),
    ("O director comeu na Llanes.", "O diretor comeu na Llanes."),
    ("O Wright foi o arquitecto.", "O Wright foi o arquiteto."),
    ("A acção do sketch é óptima.", "A ação do sketch é ótima."),
    ("O director pediu um cocktail.", "O diretor pediu um cocktail."),
    ("A Thatcher foi uma actriz?", "A Thatcher foi uma atriz?"),
    ("Os Beatles tocaram Yesterday no espectáculo.", "Os Beatles tocaram Yesterday no espetáculo."),
]


@pytest.mark.parametrize("text,expected", LOANS)
def test_one_loanword_keeps_the_sentence_converting(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


# issue 222 row 1: a foreign title in a Portuguese sentence stays, the rest converts
TITLES = [
    ("O director viu The Lord of the Rings ontem.", "O diretor viu The Lord of the Rings ontem."),
    ("A colecção inclui El Laberinto del Fauno.", "A coleção inclui El Laberinto del Fauno."),
    ("O director adorou Pirates of the Caribbean.", "O diretor adorou Pirates of the Caribbean."),
    ("O actor leu Harry Potter and the Chamber of Secrets.",
     "O ator leu Harry Potter and the Chamber of Secrets."),
    ("O director viu The Lord of the Rings e o actor também.",
     "O diretor viu The Lord of the Rings e o ator também."),
]


@pytest.mark.parametrize("text,expected", TITLES)
def test_foreign_title_inside_portuguese_sentence(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


@pytest.mark.parametrize("word, expected", [("acção", "ação"), ("óptimo", "ótimo")])
def test_one_decomposed_word_converts(word, expected):
    assert convert(unicodedata.normalize("NFD", word), "pt_1945", "ao1990-pt") == expected


# issue 224: a word of a language's word list is not also a token marker of that language
FUNCTION_WORD_MARKERS = [
    ("O director usa o software by default.", "O diretor usa o software by default."),
    ("O director usa a opção stand by.", "O diretor usa a opção stand by."),
    ("Lisboa by night: o director adoptou o projecto.", "Lisboa by night: o diretor adotou o projeto."),
    ("O director disse what.", "O diretor disse what."),
    ("O director disse who.", "O diretor disse who."),
    ("O director disse when.", "O diretor disse when."),
    ("O director disse which.", "O diretor disse which."),
    ("Óptimo, my friend, disse o director.", "Ótimo, my friend, disse o diretor."),
    ("O director by the way é óptimo.", "O diretor by the way é ótimo."),
]


@pytest.mark.parametrize("text,expected", FUNCTION_WORD_MARKERS)
def test_function_word_is_not_also_a_token_marker(text, expected):
    assert convert(text, "pt_1945", "ao1990-pt") == expected


def _lexicon(sister_markers):
    lex = Lexicon()
    lex.sister_markers = sister_markers
    lex.portuguese_function_words = frozenset({"de"})
    return lex


@pytest.mark.parametrize("spec", [
    {"portuguese_counter": True, "threshold": 3, "words": frozenset({"foo", "bar"})},
    {"portuguese_counter": True, "threshold": 3, "words": frozenset({"foo", "bar"}), "markers": []},
], ids=["no-markers-key", "empty-markers"])
def test_counter_language_without_token_markers_adds_no_marker_evidence(spec):
    lex = _lexicon({"xx": spec})
    assert portuguese_spans("O director usa foo bar.", lex) == [("O director usa foo bar.", True)]


def test_lexicon_is_released_after_use():
    lex = _lexicon({"xx": {"portuguese_counter": True, "threshold": 3,
                           "words": frozenset({"foo"}), "markers": [{"type": "token", "pattern": "^f"}]}})
    ref = weakref.ref(lex)
    portuguese_spans("O director usa foo.", lex)
    del lex
    gc.collect()
    assert ref() is None


# issue 224: a long foreign sentence with two or more function words stays unchanged
LONG_FOREIGN = [
    "The director of the film was with the actor in London.",
    "Our director said that the actor would be here at noon.",
    "She was the director of the school and the friend of his family.",
    "El director del museo llegó con la actriz a la oficina.",
    "Los directores de la escuela hablaron con los alumnos y las familias.",
    "Ella fue la directora del museo pero el director no estuvo.",
]


@pytest.mark.parametrize("text", LONG_FOREIGN)
def test_long_foreign_sentence_with_function_words_unchanged(text):
    assert convert(text, "pt_1945", "ao1990-pt") == text
