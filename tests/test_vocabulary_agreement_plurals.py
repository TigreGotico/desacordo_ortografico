import pytest

from desacordo_ortografico import convert_vocabulary

# A word before the noun takes the gender of the converted noun. The chain is the run of
# agreeing words right before the noun, so a word separated by another word stays.
AGREEMENT = [
    ("Todo o time chegou.", "pt-BR", "pt-PT", "Toda a equipa chegou."),
    ("Toda a tela quebrou.", "pt-BR", "pt-PT", "Todo o ecrã quebrou."),
    ("Todos os times chegaram.", "pt-BR", "pt-PT", "Todas as equipas chegaram."),
    ("Todas as telas quebraram.", "pt-BR", "pt-PT", "Todos os ecrãs quebraram."),
    ("Um dos times chegou.", "pt-BR", "pt-PT", "Uma das equipas chegou."),
    ("Uma das telas quebrou.", "pt-BR", "pt-PT", "Um dos ecrãs quebrou."),
    ("Nenhum dos times chegou.", "pt-BR", "pt-PT", "Nenhuma das equipas chegou."),
    ("Nenhuma das telas quebrou.", "pt-BR", "pt-PT", "Nenhum dos ecrãs quebrou."),
    ("Algum dos times chegou.", "pt-BR", "pt-PT", "Alguma das equipas chegou."),
    ("Cada um dos times chegou.", "pt-BR", "pt-PT", "Cada uma das equipas chegou."),
    ("Cada uma das telas quebrou.", "pt-BR", "pt-PT", "Cada um dos ecrãs quebrou."),
    ("Muitos dos times chegaram.", "pt-BR", "pt-PT", "Muitas das equipas chegaram."),
    ("Algumas das telas quebraram.", "pt-BR", "pt-PT", "Alguns dos ecrãs quebraram."),
    ("Vários dos times chegaram.", "pt-BR", "pt-PT", "Várias das equipas chegaram."),
    ("Dois dos times chegaram.", "pt-BR", "pt-PT", "Duas das equipas chegaram."),
    ("A mesma tela quebrou.", "pt-BR", "pt-PT", "O mesmo ecrã quebrou."),
    ("Os mesmos times chegaram.", "pt-BR", "pt-PT", "As mesmas equipas chegaram."),
    ("O outro time chegou.", "pt-BR", "pt-PT", "A outra equipa chegou."),
    ("Uma outra tela quebrou.", "pt-BR", "pt-PT", "Um outro ecrã quebrou."),
    ("A nova geladeira chegou.", "pt-BR", "pt-PT", "O novo frigorífico chegou."),
    ("Todo o pedágio subiu.", "pt-BR", "pt-PT", "Toda a portagem subiu."),
    ("A equipa chegou.", "pt-PT", "pt-BR", "O time chegou."),
    ("Toda a equipa chegou.", "pt-PT", "pt-BR", "Todo o time chegou."),
    ("Todo o ecrã quebrou.", "pt-PT", "pt-BR", "Toda a tela quebrou."),
    ("Todas as equipas chegaram.", "pt-PT", "pt-BR", "Todos os times chegaram."),
    ("Um dos ecrãs quebrou.", "pt-PT", "pt-BR", "Uma das telas quebrou."),
    ("Uma das equipas chegou.", "pt-PT", "pt-BR", "Um dos times chegou."),
    ("Nenhuma das equipas chegou.", "pt-PT", "pt-BR", "Nenhum dos times chegou."),
    ("Cada uma das equipas chegou.", "pt-PT", "pt-BR", "Cada um dos times chegou."),
    ("As mesmas equipas chegaram.", "pt-PT", "pt-BR", "Os mesmos times chegaram."),
    ("A outra equipa chegou.", "pt-PT", "pt-BR", "O outro time chegou."),
    ("O novo frigorífico chegou.", "pt-PT", "pt-BR", "A nova geladeira chegou."),
    ("As portagens subiram.", "pt-PT", "pt-BR", "Os pedágios subiram."),
]

# A word of the set that does not belong to the noun's chain, and a word that is an adverb
# or preposition, keep their form.
MUST_STAY = [
    ("Ele comeu todo o bolo e viu a tela.", "pt-BR", "pt-PT", "Ele comeu todo o bolo e viu o ecrã."),
    ("O mesmo homem viu a tela.", "pt-BR", "pt-PT", "O mesmo homem viu o ecrã."),
    ("Um homem viu a tela.", "pt-BR", "pt-PT", "Um homem viu o ecrã."),
    ("Ele disse que todo mundo viu a tela.", "pt-BR", "pt-PT", "Ele disse que todo mundo viu o ecrã."),
    ("Ela viu o time e a tela.", "pt-BR", "pt-PT", "Ela viu a equipa e o ecrã."),
    ("Mesmo o time perdeu.", "pt-BR", "pt-PT", "Mesmo a equipa perdeu."),
    ("Segundo o time, a tela quebrou.", "pt-BR", "pt-PT", "Segundo a equipa, o ecrã quebrou."),
    ("Os goleiros entraram.", "pt-BR", "pt-PT", "Os goleiros entraram."),
]

# Each plural below converts because both forms now have a regular plural: -r adds -es,
# -m becomes -ns, and a vowel adds -s.
PLURALS = [
    ("Os usuários entraram.", "pt-BR", "pt-PT", "Os utilizadores entraram."),
    ("Os utilizadores entraram.", "pt-PT", "pt-BR", "Os usuários entraram."),
    ("Os trens chegaram.", "pt-BR", "pt-PT", "Os comboios chegaram."),
    ("Os comboios chegaram.", "pt-PT", "pt-BR", "Os trens chegaram."),
    ("Os pedágios subiram.", "pt-BR", "pt-PT", "As portagens subiram."),
    ("Vi as camisolas.", "pt-PT", "pt-BR", "Vi as suéteres."),
]

# A preposition and an adjective after the noun are grammar, not vocabulary.
STRICT_XFAIL = [
    pytest.param(
        "Vou a tela.", "pt-BR", "pt-PT", "Vou ao ecrã.",
        id="preposition-a",
        marks=pytest.mark.xfail(raises=AssertionError, strict=True, reason="preposition a, see issue #186"),
    ),
    pytest.param(
        "O time inteiro chegou.", "pt-BR", "pt-PT", "A equipa inteira chegou.",
        id="adjective-after-noun",
        marks=pytest.mark.xfail(raises=AssertionError, strict=True, reason="adjective agreement, see issue #186"),
    ),
]

ROWS = AGREEMENT + MUST_STAY + PLURALS


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_agreement_and_plural_rows(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.parametrize("text, source, target, expected", STRICT_XFAIL)
def test_strict_xfail_rows_name_issue_186(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_second_pass_changes_nothing(text, source, target, expected):
    once = convert_vocabulary(text, source, target)
    assert convert_vocabulary(once, source, target) == once
