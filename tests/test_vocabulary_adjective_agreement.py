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
