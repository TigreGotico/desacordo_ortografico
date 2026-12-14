import pytest

from desacordo_ortografico import convert_grammar


def to_pt(text):
    return convert_grammar(text, "pt-BR", "pt-PT")


@pytest.mark.parametrize(
    "text, expected",
    [
        # linguonnx probe row, and the same sentence in pt-PT spelling
        ("Você deve se registrar antes de sexta-feira.", "Você deve registrar-se antes de sexta-feira."),
        ("Você deve se registar antes de sexta-feira.", "Você deve registar-se antes de sexta-feira."),
        # one sentence per auxiliary
        ("Ele vem se lembrar.", "Ele vem lembrar-se."),
        ("Ele vai se casar com ela.", "Ele vai casar-se com ela."),
        ("Ele vai se deitar e dormir.", "Ele vai deitar-se e dormir."),
        ("Eu posso me enganar.", "Eu posso enganar-me."),
        ("Ela quer te ver amanhã.", "Ela quer ver-te amanhã."),
        ("Ele vai se deitar cedo.", "Ele vai deitar-se cedo."),
        ("Ele veio se queixar do barulho.", "Ele veio queixar-se do barulho."),
        ("Poderá nos dizer alguma coisa?", "Poderá dizer-nos alguma coisa?"),
        ("Eles vão me buscar à estação.", "Eles vão buscar-me à estação."),
        ("Nós devemos nos preparar.", "Nós devemos preparar-nos."),
        ("Vamos nos encontrar na praça.", "Vamos encontrar-nos na praça."),
        ("Ele ia lhe contar tudo.", "Ele ia contar-lhe tudo."),
        ("Eu queria te abraçar.", "Eu queria abraçar-te."),
        ("Podíamos nos sentar aqui.", "Podíamos sentar-nos aqui."),
        ("Fomos nos registrar ontem.", "Fomos registrar-nos ontem."),
        ("Ela virá nos visitar em maio.", "Ela virá visitar-nos em maio."),
        ("Eu deveria lhes pedir desculpa.", "Eu deveria pedir-lhes desculpa."),
        ("Ele pode se pôr de pé.", "Ele pode pôr-se de pé."),
        ("Eu vou me pôr a caminho.", "Eu vou pôr-me a caminho."),
        ("Ele quer se vestir.", "Ele quer vestir-se."),
        ("Se puder, vá se deitar.", "Se puder, vá deitar-se."),
        ("VOCÊ DEVE SE REGISTRAR.", "VOCÊ DEVE REGISTRAR-SE."),
        # a pause ends the span of an attractor
        ("Ontem, vou me deitar cedo.", "Ontem, vou deitar-me cedo."),
        ("Não, você deve se registrar.", "Não, você deve registrar-se."),
        ("Ele disse que não; você deve se registrar.", "Ele disse que não; você deve registrar-se."),
        ("Ele saiu e vai se deitar.", "Ele saiu e vai deitar-se."),
        ("Ele vai se deitar ou se levantar.", "Ele vai deitar-se ou se levantar."),
    ],
)
def test_locution_enclisis(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Você não deve se registrar.",
        "Ele nunca vai se deitar.",
        "Ninguém pode se queixar.",
        "Ele já vai se deitar.",
        "Quando ia se deitar, chorou.",
        "Quando ele ia se deitar, chorou.",
        "Quem pode se lembrar?",
        "Como você pode se queixar?",
        "Ele disse que você deve se registrar.",
        "Embora queira se deitar, trabalha.",
        "Ele só quer se deitar.",
        "Talvez ele vá se deitar.",
        "Ele também vai se deitar.",
        "Todos devem se registrar.",
        "Ambos querem se deitar.",
        "Alguém pode se queixar.",
        "Ou ele vai se deitar ou ele vai se levantar.",
        "Se ele ia se deitar, calou-se.",
        "Que poderá nos dizer aquele homem?",
        # the pronouns o, a, os, as are out of scope
        "Ele vai o ver.",
        # a preposition between the auxiliary and the infinitive
        "Ele precisa de se deitar.",
        "Ele vai se deitando.",
        "Eu tenho que me deitar.",
        # nouns that end like an infinitive
        "Eu vou se encontrar tempo.",
        "Vou se conhecer alguém lá.",
        "Eu vou se sentir vontade.",
        "Vou se encontrar alguém.",
        "Eu vou se encontrar a chave.",
        "Eu vou se encontrar a Maria.",
        "Ela vai se apresentar a proposta.",
        "Eu vou se puder.",
        "Eu vou se chegar a tempo.",
        "Ele vem se quiser.",
        "Ele vai se tiver tempo.",
        "Você deve {se registrar}.",
        "Ele vai nos bar.",
        "Eles vão nos lar.",
        "Ele pode me favor.",
        # no clitic
        "Você deve registrar-se antes de sexta-feira.",
        "Você deve registrar antes de sexta-feira.",
        # a template slot
        "{deve se registrar}",
        "Você deve {se} registrar.",
    ],
)
def test_locution_stays(text):
    assert to_pt(text) == text


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Me desculpe.", "Desculpe-me."),
        ("Me desculpe se falei demais.", "Desculpe-me se falei demais."),
        ("Me arrepio todo.", "Arrepio-me todo."),
        ("Te amo muito.", "Amo-te muito."),
        ("Lhe peço desculpa.", "Peço-lhe desculpa."),
        ("Lhes dou o livro.", "Dou-lhes o livro."),
        ("Vos digo a verdade.", "Digo-vos a verdade."),
        ("Se trata de um erro.", "Trata-se de um erro."),
        ("Se tratam de dois erros.", "Tratam-se de dois erros."),
        ("Ele saiu. Me ajuda?", "Ele saiu. Ajuda-me?"),
        ("Chegou tarde! Me diga o porquê.", "Chegou tarde! Diga-me o porquê."),
        ("— Me desculpe, senhor.", "— Desculpe-me, senhor."),
        ("«Me desculpe», disse ele.", "«Desculpe-me», disse ele."),
        ("Primeira linha.\nMe desculpe.", "Primeira linha.\nDesculpe-me."),
        ("ME DESCULPE.", "DESCULPE-ME."),
    ],
)
def test_sentence_initial_clitic(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Me dirá amanhã.",
        "Me deixaria ir.",
        "Te levarei lá.",
        "Lhe darão o prémio.",
        "Se puder, venha.",
        "Se você quiser, venha.",
        "Se chama João.",
        "Se vê muito.",
        "Nos jardins há flores.",
        "Nos ajude.",
        "Te Deum laudamus.",
        "Ele disse me desculpe.",
        "Eu me sento na rede.",
        "{Me} desculpe.",
        "Desculpe-me.",
    ],
)
def test_sentence_initial_stays(text):
    assert to_pt(text) == text


def test_every_rule_in_one_text():
    text = "Me desculpe, mas eu havia pedido e você deve se registrar. Ele está comendo."
    assert to_pt(text) == "Desculpe-me, mas eu tinha pedido e você deve registrar-se. Ele está a comer."


def test_other_directions_unchanged():
    text = "Você deve se registrar. Me desculpe."
    assert convert_grammar(text, "pt-PT", "pt-BR") == text
    assert convert_grammar(text, "pt-BR", "pt-BR") == text
