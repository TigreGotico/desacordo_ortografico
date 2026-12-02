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
        ("A rapariga chegou.", "pt-PT", "pt-BR", "A rapariga chegou."),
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
        ("Os ônibus passaram.", "pt-BR", "pt-PT", "Os ônibus passaram."),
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


def test_unknown_lect_raises():
    with pytest.raises(ValueError):
        convert_vocabulary("ônibus", "pt-BR", "pt-AO")
    with pytest.raises(ValueError):
        convert_vocabulary("ônibus", "pt", "pt-PT")


def test_false_friends_are_never_changed():
    for word in tugalex.false_friends():
        for source, target in (("pt-BR", "pt-PT"), ("pt-PT", "pt-BR")):
            assert convert_vocabulary(word, source, target) == word


def test_revision_is_tugalex_version():
    assert vocabulary_revision() == tugalex.version.VERSION_STR
