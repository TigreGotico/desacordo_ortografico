import pytest

from desacordo_ortografico import convert_vocabulary

# Issue #215: a numeral is transparent in the agreement chain, a digit group is one numeral,
# a gendered cardinal joined by "ou" stays in the chain, and an invariable plural agrees.
CHAIN_ROWS = [
    ("Os 3 primeiros times venceram.", "pt-BR", "pt-PT", "As 3 primeiras equipas venceram."),
    ("Os três primeiros times venceram.", "pt-BR", "pt-PT", "As três primeiras equipas venceram."),
    ("As 1.000 telas chegaram.", "pt-BR", "pt-PT", "Os 1.000 ecrãs chegaram."),
    ("As 10 000 telas chegaram.", "pt-BR", "pt-PT", "Os 10 000 ecrãs chegaram."),
    ("As duas ou três telas apagaram.", "pt-BR", "pt-PT", "Os dois ou três ecrãs apagaram."),
    ("Os dez ônibus param aqui.", "pt-BR", "pt-PT", "Os dez autocarros param aqui."),
    ("Os ônibus param aqui.", "pt-BR", "pt-PT", "Os autocarros param aqui."),
    ("Dois ônibus chegaram.", "pt-BR", "pt-PT", "Dois autocarros chegaram."),
    ("Os dez autocarros param aqui.", "pt-PT", "pt-BR", "Os dez ônibus param aqui."),
    ("Os autocarros param.", "pt-PT", "pt-BR", "Os ônibus param."),
]

# Issue #215: a sentence-initial pair word before an all-caps word is not a name.
NAME_ROWS = [
    ("Tela OLED é boa.", "pt-BR", "pt-PT", "Ecrã OLED é boa."),
]

# Current behaviour that must not change.
CONTROL_ROWS = [
    ("O ônibus chegou.", "pt-BR", "pt-PT", "O autocarro chegou."),
    ("Um ônibus chegou.", "pt-BR", "pt-PT", "Um autocarro chegou."),
    ("Vi 1 ônibus.", "pt-BR", "pt-PT", "Vi 1 autocarro."),
    ("A tela é nova.", "pt-BR", "pt-PT", "O ecrã é nova."),
    ("Todas essas telas", "pt-BR", "pt-PT", "Todos esses ecrãs"),
    ("Uma dessas telas", "pt-BR", "pt-PT", "Um desses ecrãs"),
    ("Em 2.024 a tela quebrou.", "pt-BR", "pt-PT", "Em 2.024 o ecrã quebrou."),
    ("Tela Maria chegou.", "pt-BR", "pt-PT", "Tela Maria chegou."),
    ("Os dois ecrãs", "pt-PT", "pt-BR", "As duas telas"),
]

ROWS = CHAIN_ROWS + NAME_ROWS + CONTROL_ROWS


@pytest.mark.parametrize("text, source, target, expected", ROWS)
def test_issue_215_rows(text, source, target, expected):
    assert convert_vocabulary(text, source, target) == expected
