"""An adjective right after a noun follows the noun when the swap changes its gender."""
import pytest

from desacordo_ortografico import convert_vocabulary

# (source, target, text, gold), written by hand
CASES = [
    ("pt-BR", "pt-PT", "A minha tela nova.", "O meu ecrã novo."),
    ("pt-BR", "pt-PT", "As minhas telas novas.", "Os meus ecrãs novos."),
    ("pt-PT", "pt-BR", "O meu ecrã novo.", "A minha tela nova."),
    ("pt-BR", "pt-PT", "A tela grande quebrou.", "O ecrã grande quebrou."),
    ("pt-BR", "pt-PT", "O usuário novo chegou.", "O utilizador novo chegou."),
    ("pt-BR", "pt-PT", "A tela quebra.", "O ecrã quebra."),
    ("pt-BR", "pt-PT", "A TELA NOVA.", "O ECRÃ NOVO."),
    ("pt-BR", "pt-PT", "Vi a tela Nova.", "Vi o ecrã Novo."),
    ("pt-BR", "pt-PT", "Comprei uma tela quebrada.", "Comprei um ecrã quebrado."),
]


@pytest.mark.parametrize("source,target,text,gold", CASES)
def test_adjective_follows_the_swapped_noun(source, target, text, gold):
    assert convert_vocabulary(text, source, target) == gold

# a word with a form that is also a verb form stays as written
VERB_CASES = [
    ("pt-BR", "pt-PT", "A tela leva tempo a ligar.", "O ecrã leva tempo a ligar."),
    ("pt-BR", "pt-PT", "A tela limpa sozinha.", "O ecrã limpa sozinha."),
    ("pt-BR", "pt-PT", "A tela estreita a imagem.", "O ecrã estreita a imagem."),
    ("pt-PT", "pt-BR", "O ecrã leve.", "A tela leve."),
    ("pt-BR", "pt-PT", "Vi a tela {x} nova.", "Vi o ecrã {x} nova."),
]


@pytest.mark.parametrize("source,target,text,gold", VERB_CASES)
def test_verb_forms_and_slots_stay(source, target, text, gold):
    assert convert_vocabulary(text, source, target) == gold


def test_vocabulary_and_grammar_agree_in_either_order():
    from desacordo_ortografico import convert_grammar

    text = "A minha tela nova está funcionando."
    gold = "O meu ecrã novo está a funcionar."
    assert convert_grammar(convert_vocabulary(text, "pt-BR", "pt-PT"), "pt-BR", "pt-PT") == gold
    assert convert_vocabulary(convert_grammar(text, "pt-BR", "pt-PT"), "pt-BR", "pt-PT") == gold
