import time

import pytest
import tugalex

from desacordo_ortografico import convert_vocabulary, vocabulary_revision


@pytest.mark.parametrize(
    "text, source, target, expected",
    [
        ("Pego o ônibus agora.", "pt-BR", "pt-PT", "Pego o autocarro agora."),
        ("Tomo café da manhã cedo.", "pt-BR", "pt-PT", "Tomo pequeno-almoço cedo."),
        ("Meu celular tocou.", "pt-BR", "pt-PT", "Meu telemóvel tocou."),
        ("Pego o autocarro agora.", "pt-PT", "pt-BR", "Pego o ônibus agora."),
        ("O pequeno-almoço é às oito.", "pt-PT", "pt-BR", "O café da manhã é às oito."),
        ("O telemóvel tocou.", "pt-PT", "pt-BR", "O celular tocou."),
        ("Ônibus lotado.", "pt-BR", "pt-PT", "Autocarro lotado."),
        ("ÔNIBUS LOTADO", "pt-BR", "pt-PT", "AUTOCARRO LOTADO"),
        ("Café da manhã e café da tarde.", "pt-BR", "pt-PT", "Pequeno-almoço e café da tarde."),
        ("Mostre a carteira de motorista.", "pt-BR", "pt-PT", "Mostre a carta de condução."),
        ("Atravesse na faixa de pedestres.", "pt-BR", "pt-PT", "Atravesse na passadeira."),
        ("O trem chegou.", "pt-BR", "pt-PT", "O comboio chegou."),
        ("Vou tremer de frio.", "pt-BR", "pt-PT", "Vou tremer de frio."),
        ("A rapariga chegou.", "pt-PT", "pt-BR", "A moça chegou."),
        ("Rapariga nova na turma.", "pt-PT", "pt-BR", "Moça nova na turma."),
        ("Fiquei na bicha do supermercado.", "pt-PT", "pt-BR", "Fiquei na fila do supermercado."),
        ("O banheiro da praia salvou a criança.", "pt-PT", "pt-BR", "O salva-vidas da praia salvou a criança."),
        ("O banheiro está ocupado.", "pt-PT", "pt-BR", "O banheiro está ocupado."),
        ("Comi rojões ao almoço.", "pt-PT", "pt-BR", "Comi rojões ao almoço."),
        ("Atravessa na passadeira.", "pt-PT", "pt-BR", "Atravessa na faixa de pedestres."),
        ("Qual é o teu apelido?", "pt-PT", "pt-BR", "Qual é o teu sobrenome?"),
        ("Fez uma cueca ao defesa no jogo de futebol.", "pt-PT", "pt-BR", "Fez uma caneta ao defesa no jogo de futebol."),
        ("Paguei a propina da universidade.", "pt-PT", "pt-BR", "Paguei a propina da universidade."),
        ("Ele pagou propina ao fiscal.", "pt-BR", "pt-PT", "Ele pagou suborno ao fiscal."),
        ("Ela dormiu de camisola.", "pt-BR", "pt-PT", "Ela dormiu de camisa de dormir."),
        ("Que legal!", "pt-BR", "pt-PT", "Que legal!"),
        ("A passadeira do corredor é vermelha.", "pt-BR", "pt-PT", "A passadeira do corredor é vermelha."),
        ("Ganhou um broche de ouro.", "pt-BR", "pt-PT", "Ganhou um broche de ouro."),
        ("A passadeira passou a roupa a ferro.", "pt-BR", "pt-PT", "A engomadeira passou a roupa a ferro."),
        ("A rapariga chegou.", "pt-BR", "pt-PT", "A rapariga chegou."),
        ("Pego o ônibus.", "pt-BR", "pt-BR", "Pego o ônibus."),
        ("Olho a tela.", "pt-BR", "pt-PT", "Olho o ecrã."),
        ("Está na tela.", "pt-BR", "pt-PT", "Está no ecrã."),
        ("A tela quebrou.", "pt-BR", "pt-PT", "O ecrã quebrou."),
        ("O meu time ganhou.", "pt-BR", "pt-PT", "A minha equipa ganhou."),
        ("Gosto do nosso time.", "pt-BR", "pt-PT", "Gosto da nossa equipa."),
        ("Meu time ganhou.", "pt-BR", "pt-PT", "Minha equipa ganhou."),
        ("A minha equipa ganhou.", "pt-PT", "pt-BR", "O meu time ganhou."),
        ("Gosto da nossa equipa.", "pt-PT", "pt-BR", "Gosto do nosso time."),
        ("Vi as telas.", "pt-BR", "pt-PT", "Vi os ecrãs."),
        ("Os meus times ganharam.", "pt-BR", "pt-PT", "As minhas equipas ganharam."),
        ("Vi os ecrãs.", "pt-PT", "pt-BR", "Vi as telas."),
        ("As minhas equipas ganharam.", "pt-PT", "pt-BR", "Os meus times ganharam."),
        ("Mostre as carteiras de motorista.", "pt-BR", "pt-PT", "Mostre as cartas de condução."),
        ("Os ônibus passaram.", "pt-BR", "pt-PT", "Os autocarros passaram."),
        ("Os caminhões passaram.", "pt-BR", "pt-PT", "Os caminhões passaram."),
        ("Olho o ecrã.", "pt-PT", "pt-BR", "Olho a tela."),
        ("Está no ecrã.", "pt-PT", "pt-BR", "Está na tela."),
        ("O ecrã quebrou.", "pt-PT", "pt-BR", "A tela quebrou."),
        ("Comprei uma geladeira.", "pt-BR", "pt-PT", "Comprei um frigorífico."),
        ("O time ganhou.", "pt-BR", "pt-PT", "A equipa ganhou."),
        ("Paguei o pedágio.", "pt-BR", "pt-PT", "Paguei a portagem."),
        ("Pelo ônibus.", "pt-BR", "pt-PT", "Pelo autocarro."),
    ],
)
def test_convert_vocabulary(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.parametrize(
    "text, source, target, noun",
    [
        ("O banheiro está ocupado.", "pt-BR", "pt-PT", "casa de banho"),
        ("Qual é o seu apelido?", "pt-BR", "pt-PT", "alcunha"),
        ("Comprei uma camisola nova.", "pt-PT", "pt-BR", "suéter"),
    ],
)
def test_false_friend_noun_is_translated(text, source, target, noun):
    assert noun in convert_vocabulary(text, source, target)


@pytest.mark.parametrize(
    "text, source, target, expected",
    [
        ("O banheiro está ocupado.", "pt-BR", "pt-PT", "A casa de banho está ocupado."),
        ("Qual é o seu apelido?", "pt-BR", "pt-PT", "Qual é a sua alcunha?"),
        ("Comprei uma camisola nova.", "pt-PT", "pt-BR", "Comprei uma suéter nova."),
        ("Foi a lançar rojões.", "pt-BR", "pt-PT", "Foi a lançar foguetes."),
        ("Os banheiros estão ocupados.", "pt-BR", "pt-PT", "As casas de banho estão ocupados."),
        ("As raparigas chegaram.", "pt-PT", "pt-BR", "As moças chegaram."),
        ("Vieram dois putos.", "pt-PT", "pt-BR", "Vieram dois garotos."),
    ],
)
def test_false_friends_agree_with_their_equivalent(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.xfail(raises=AssertionError, strict=True, reason="adjective agreement, see issue #186")
def test_false_friend_adjective_agrees():
    assert convert_vocabulary("O banheiro está ocupado.", "pt-BR", "pt-PT") == "A casa de banho está ocupada."


def test_unknown_lect_raises():
    with pytest.raises(ValueError):
        convert_vocabulary("ônibus", "pt-BR", "pt-AO")
    with pytest.raises(ValueError):
        convert_vocabulary("ônibus", "pt", "pt-PT")


def test_false_friends_follow_their_default_sense():
    for word in tugalex.false_friends():
        for source, target in (("pt-BR", "pt-PT"), ("pt-PT", "pt-BR")):
            expected = tugalex.false_friend_equivalent(word, source, target) or word
            assert convert_vocabulary(word, source, target) == expected


def test_revision_is_tugalex_version():
    assert vocabulary_revision() == tugalex.version.VERSION_STR


@pytest.mark.parametrize(
    "text",
    [
        "Vê https://banheiro.com hoje.",
        "Escreve para ônibus@mail.com.",
        "www.banheiro.pt",
        "O ficheiro banheiro.txt",
        "#banheiro",
        "@rojão",
    ],
)
def test_urls_emails_and_handles_are_unchanged(text):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text",
    [
        "Moro na Rua do Banheiro.",
        "O Sr. Rojão chegou.",
        "Sr. Rojão",
        "A Maria Banheiro ligou.",
    ],
)
def test_names_are_unchanged(text):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text, source, target, expected",
    [
        ("Banheiro ocupado.", "pt-BR", "pt-PT", "Casa de banho ocupado."),
        ("BANHEIRO OCUPADO", "pt-BR", "pt-PT", "CASA DE BANHO OCUPADO"),
        ("A casa de banho está livre.", "pt-PT", "pt-BR", "O banheiro está livre."),
        ("Vou à casa de banho.", "pt-PT", "pt-BR", "Vou ao banheiro."),
        ("Venho da casa de banho.", "pt-PT", "pt-BR", "Venho do banheiro."),
        ("Na casa de banho há sabão.", "pt-PT", "pt-BR", "No banheiro há sabão."),
        ("Numa casa de banho há sabão.", "pt-PT", "pt-BR", "Num banheiro há sabão."),
        ("Vi as casas de banho.", "pt-PT", "pt-BR", "Vi os banheiros."),
        ("Vou às casas de banho.", "pt-PT", "pt-BR", "Vou aos banheiros."),
        ("Vou ao banheiro.", "pt-BR", "pt-PT", "Vou à casa de banho."),
    ],
)
def test_phrase_determiners_follow_the_gender_of_the_pair(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Aviso: Ônibus atrasado.", "Aviso: Autocarro atrasado."),
        ("Ele disse: Banheiro fechado.", "Ele disse: Casa de banho fechado."),
        ("Use a tela/teclado.", "Use o ecrã/teclado."),
        ("Use a tela e/ou o ônibus.", "Use o ecrã e/ou o autocarro."),
    ],
)
def test_word_after_colon_and_slash_converts(text, expected):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == expected


@pytest.mark.parametrize(
    "text",
    [
        "https://banheiro.com/a/b",
        "docs/banheiro.md",
        "foo@banheiro.pt",
        "Rua do Banheiro",
        "Sr. Rojão",
    ],
)
def test_address_and_name_guards_hold_after_colon_and_slash_fix(text):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == text


def test_title_case_text_stays_unconverted():
    assert convert_vocabulary("Onde Fica o Banheiro", "pt-BR", "pt-PT") == "Onde Fica o Banheiro"


@pytest.mark.parametrize(
    "text",
    [
        "/home/user/banheiro",
        "C:/banheiro/x",
        "./banheiro/tela",
        "../banheiro",
        "~/banheiro",
        "/banheiro",
    ],
)
def test_rooted_paths_stay_unchanged(text):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Use a tela/teclado.", "Use o ecrã/teclado."),
        ("ônibus/trem/metrô", "autocarro/comboio/metrô"),
        ("Caminhão/ônibus", "Camião/autocarro"),
    ],
)
def test_words_joined_by_a_slash_convert(text, expected):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == expected


def test_slash_path_without_a_leading_mark_converts():
    # Documents today's behaviour: a relative path with no leading ./ or ../ reads as prose.
    assert convert_vocabulary("src/banheiro/tela", "pt-BR", "pt-PT") == "src/casa de banho/ecrã"


@pytest.mark.parametrize(
    "text",
    [
        "Banco do Brasil: Ônibus Grátis",
        "Equipe: Banheiro Limpo Lda.",
    ],
)
def test_capitalised_run_after_a_colon_is_a_name(text):
    assert convert_vocabulary(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text, source, target, expected",
    [
        ("Olá {usuário}, abra a {tela} com o mouse.", "pt-BR", "pt-PT", "Olá {usuário}, abra a {tela} com o rato."),
        ("Abra a {tela}.", "pt-BR", "pt-PT", "Abra a {tela}."),
        ("{banheiro}", "pt-BR", "pt-PT", "{banheiro}"),
        ("O {ônibus} chegou.", "pt-BR", "pt-PT", "O {ônibus} chegou."),
        ("{{tela}}", "pt-BR", "pt-PT", "{{tela}}"),
        ("<tela>", "pt-BR", "pt-PT", "<tela>"),
        ("%(tela)s", "pt-BR", "pt-PT", "%(tela)s"),
        ("$tela", "pt-BR", "pt-PT", "$tela"),
        ("${tela}", "pt-BR", "pt-PT", "${tela}"),
        ("[tela]", "pt-BR", "pt-PT", "[ecrã]"),
        ("{tela e o mouse", "pt-BR", "pt-PT", "{ecrã e o rato"),
        ("A tela {size} é nova.", "pt-BR", "pt-PT", "O ecrã {size} é nova."),
        ("{rato}", "pt-PT", "pt-BR", "{rato}"),
    ],
)
def test_template_slots_are_unchanged(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


_SENTENCE = "O usuário abriu a tela com o mouse e foi ao banheiro de ônibus. "


def _best_time(text):
    best = float("inf")
    for _ in range(3):
        start = time.perf_counter()
        convert_vocabulary(text, "pt-BR", "pt-PT")
        best = min(best, time.perf_counter() - start)
    return best


def test_convert_vocabulary_scales_linearly():
    assert _best_time(_SENTENCE * 1600) < 8 * _best_time(_SENTENCE * 400)


def test_repeated_sentences_convert_like_one():
    assert convert_vocabulary(_SENTENCE * 3, "pt-BR", "pt-PT") == convert_vocabulary(_SENTENCE, "pt-BR", "pt-PT") * 3
