import pytest

from desacordo_ortografico import convert_grammar


def to_pt(text):
    return convert_grammar(text, "pt-BR", "pt-PT")


@pytest.mark.parametrize(
    "text, expected",
    [
        # linguonnx probe rows 7, 17 and 29
        ("Estou comendo uma maçã.", "Estou a comer uma maçã."),
        ("Ele está lendo um livro.", "Ele está a ler um livro."),
        ("Estou trabalhando hoje.", "Estou a trabalhar hoje."),
    ],
)
def test_probe_rows(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Eu estou cantando.", "Eu estou a cantar."),
        ("Tu estás dormindo.", "Tu estás a dormir."),
        ("Nós estamos jantando.", "Nós estamos a jantar."),
        ("Vós estais comendo.", "Vós estais a comer."),
        ("Eles estão vendo televisão.", "Eles estão a ver televisão."),
        ("Eu estava lendo.", "Eu estava a ler."),
        ("Nós estávamos saindo.", "Nós estávamos a sair."),
        ("Eles estavam fazendo bolos.", "Eles estavam a fazer bolos."),
        ("Ontem estive trabalhando.", "Ontem estive a trabalhar."),
        ("Ele esteve pensando nisso.", "Ele esteve a pensar nisso."),
        ("Eles estiveram dizendo isso.", "Eles estiveram a dizer isso."),
        ("Ele estivera esperando.", "Ele estivera a esperar."),
        ("Amanhã estarei estudando.", "Amanhã estarei a estudar."),
        ("Ela estará dormindo.", "Ela estará a dormir."),
        ("Eu estaria rindo.", "Eu estaria a rir."),
        ("Talvez ele esteja chegando.", "Talvez ele esteja a chegar."),
        ("Se eu estivesse sabendo, avisava.", "Se eu estivesse a saber, avisava."),
        ("Quando você estiver olhando, diga.", "Quando você estiver a olhar, diga."),
        ("Ao estarmos conversando, ele saiu.", "Ao estarmos a conversar, ele saiu."),
        ("Vai estar chegando às oito.", "Vai estar a chegar às oito."),
        ("Estando dormindo, não ouviu.", "Estando a dormir, não ouviu."),
        ("Tem estado chovendo muito.", "Tem estado a chover muito."),
        ("Esteja ouvindo isto.", "Esteja a ouvir isto."),
        ("Estejam esperando lá fora.", "Estejam a esperar lá fora."),
    ],
)
def test_every_estar_form_converts(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Ele está pondo a mesa.", "Ele está a pôr a mesa."),
        ("Ela está compondo uma canção.", "Ela está a compor uma canção."),
        ("Estou dispondo os livros.", "Estou a dispor os livros."),
        ("Estamos supondo demais.", "Estamos a supor demais."),
        ("Eles estão expondo as obras.", "Eles estão a expor as obras."),
        ("Estou vindo de Lisboa.", "Estou a vir de Lisboa."),
        ("Estou indo embora.", "Estou a ir embora."),
        ("Estou tendo dúvidas.", "Estou a ter dúvidas."),
        ("Está sendo feito agora.", "Está a ser feito agora."),
        ("Estou saindo agora.", "Estou a sair agora."),
        ("Estou construindo uma casa.", "Estou a construir uma casa."),
        ("Está mantendo a calma.", "Está a manter a calma."),
        ("Estou dando aulas.", "Estou a dar aulas."),
    ],
)
def test_irregular_gerunds(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("ESTOU COMENDO UMA MAÇÃ.", "ESTOU A COMER UMA MAÇÃ."),
        ("ELE ESTÁ PONDO A MESA.", "ELE ESTÁ A PÔR A MESA."),
        ("Está chovendo.", "Está a chover."),
        ("ESTÁ CHOVENDO.", "ESTÁ A CHOVER."),
        ("Ele está   lendo.", "Ele está   a   ler."),
    ],
)
def test_case_and_spacing(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Estou fazendo-o agora.",
        "Estava vendo-a ontem.",
        "Estou me lavando.",
        "Ele estava, sem dúvida, comendo.",
        "Ele estava sem dúvida comendo.",
        "Ele anda comendo mal.",
        "Ela ficou esperando.",
        "Continuo trabalhando.",
        "Ele vive reclamando.",
        "Ele está-se lavando.",
        "Ele está, comendo.",
        "Comendo, ele está feliz.",
        "Estou a comer uma maçã.",
        "Ele esteve a ler.",
    ],
)
def test_other_constructions_stay_as_written(text):
    assert to_pt(text) == text


@pytest.mark.parametrize(
    "text",
    [
        "A sopa está linda.",
        "O poço está fundo.",
        "Está em segundo lugar.",
        "O mundo está redondo.",
        "O rio está profundo.",
        "O vento está brando.",
        "O filme está tremendo.",
        "O caso está findo.",
        "A casa está hedionda.",
        "Entre os presentes estava Fernando Henrique Cardoso.",
        "Entre os presentes estava Armando Silva.",
        "Quem está Orlando visitando?",
        "O que está Rolando?",
        "Está remendo.",
        "Estou quando ele chegar.",
        "O Estado comendo muito.",
        "O estado vendo tudo.",
        "Ele está bem.",
        "A esta hora estou lá.",
    ],
)
def test_ndo_words_that_are_not_gerunds_stay_as_written(text):
    assert to_pt(text) == text


@pytest.mark.parametrize(
    "text, expected",
    [
        ("{nome} está comendo.", "{nome} está a comer."),
        ("Ele está {comendo}.", "Ele está {comendo}."),
        ("Ele {está comendo} agora.", "Ele {está comendo} agora."),
        ("{está} comendo.", "{está} comendo."),
        ("Estou comendo {fruta}.", "Estou a comer {fruta}."),
        ("Olá %s, estás dormindo?", "Olá %s, estás a dormir?"),
    ],
)
def test_template_slots(text, expected):
    assert to_pt(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "Estou comendo uma maçã.",
        "Ele está lendo um livro.",
        "Estou trabalhando hoje.",
        "Ele havia estado comendo.",
    ],
)
def test_pt_pt_to_pt_br_and_same_lect_change_nothing(text):
    assert convert_grammar(text, "pt-PT", "pt-BR") == text
    assert convert_grammar(text, "pt-BR", "pt-BR") == text


def test_both_rules_apply_in_one_sentence():
    assert to_pt("Ele havia sido avisado e estava comendo.") == "Ele tinha sido avisado e estava a comer."
    assert to_pt("Ele havia estado comendo.") == "Ele tinha estado a comer."
    assert to_pt("Nós havíamos estado trabalhando.") == "Nós tínhamos estado a trabalhar."


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Está comendo e bebendo.", "Está a comer e a beber."),
        ("Estava lendo ou escrevendo.", "Estava a ler ou a escrever."),
        ("Está comendo e bebendo e dormindo.", "Está a comer e a beber e a dormir."),
        ("ESTÁ COMENDO E BEBENDO.", "ESTÁ A COMER E A BEBER."),
        ("Está comendo e bebendo-o.", "Está a comer e bebendo-o."),
        ("Está comendo e {bebendo}.", "Está a comer e {bebendo}."),
        ("Está comendo e Fernando.", "Está a comer e Fernando."),
        ("Estava lendo, escrevendo e pensando.", "Estava a ler, escrevendo e pensando."),
        ("Come e bebendo.", "Come e bebendo."),
    ],
)
def test_coordinated_gerunds(text, expected):
    assert to_pt(text) == expected
