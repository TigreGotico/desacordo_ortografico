import pytest

from desacordo_ortografico import convert_grammar, convert_vocabulary


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Ele havia sido avisado.", "Ele tinha sido avisado."),
        ("Elas haviam estado lá.", "Elas tinham estado lá."),
        ("Se houvesse sabido, teria vindo.", "Se tivesse sabido, teria vindo."),
        ("Havia já chegado quando liguei.", "Tinha já chegado quando liguei."),
        ("Depois de haver feito tudo, saiu.", "Depois de ter feito tudo, saiu."),
        ("Havendo terminado, saiu.", "Tendo terminado, saiu."),
        ("Quando houver terminado, avisa.", "Quando tiver terminado, avisa."),
        ("Haviam dito que sim.", "Tinham dito que sim."),
        ("HAVIA SIDO AVISADO", "TINHA SIDO AVISADO"),
        ("Havia sido avisado.", "Tinha sido avisado."),
        ("Houveram ganho o prémio.", "Tiveram ganho o prémio."),
        ("Havíamos feito o bolo.", "Tínhamos feito o bolo."),
    ],
)
def test_haver_with_participle_becomes_ter(text, expected):
    assert convert_grammar(text, "pt-BR", "pt-PT") == expected


@pytest.mark.parametrize(
    "text",
    [
        "Havia muita gente na rua.",
        "Havia feridos no local.",
        "Haviam presos os ladrões.",
        "Havia escrita na parede uma frase.",
        "Havia já sempre chegado.",
        "Há dois anos que não o vejo.",
        "Hei de ir a Lisboa.",
        "Havia de ser bonito.",
        "Os haveres da família.",
        "Não há sido fácil.",
        "Deve haver pão.",
        "Ele tinha sido avisado.",
        "",
    ],
)
def test_text_without_the_rule_is_unchanged(text):
    assert convert_grammar(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text",
    [
        "Ele tinha sido avisado.",
        "Ele havia sido avisado.",
        "Elas haviam estado lá.",
        "Se houvesse sabido, teria vindo.",
        "Havia já chegado quando liguei.",
        "Depois de haver feito tudo, saiu.",
        "Havendo terminado, saiu.",
        "Quando houver terminado, avisa.",
        "Haviam dito que sim.",
    ],
)
def test_pt_pt_to_pt_br_changes_nothing(text):
    assert convert_grammar(text, "pt-PT", "pt-BR") == text


def test_same_lect_returns_the_text():
    assert convert_grammar("Ele havia sido avisado.", "pt-BR", "pt-BR") == "Ele havia sido avisado."


def test_empty_text():
    assert convert_grammar("", "pt-BR", "pt-PT") == ""


def test_unknown_lect_raises_like_convert_vocabulary():
    with pytest.raises(ValueError):
        convert_vocabulary("ônibus", "pt-BR", "pt-AO")
    with pytest.raises(ValueError):
        convert_grammar("Ele havia sido avisado.", "pt-BR", "pt-AO")
    with pytest.raises(ValueError):
        convert_grammar("Ele havia sido avisado.", "pt", "pt-PT")


@pytest.mark.xfail(
    raises=AssertionError,
    strict=True,
    reason="desacordo_ortografico#196: existential haver before a noun in -ado/-ido",
)
def test_existential_haver_before_a_noun_in_ado_is_unchanged():
    assert convert_grammar("Havia gelado na mesa.", "pt-BR", "pt-PT") == "Havia gelado na mesa."
