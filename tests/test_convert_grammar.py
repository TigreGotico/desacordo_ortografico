import pytest

from desacordo_ortografico import convert_grammar, convert_vocabulary


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Ele havia sido avisado.", "Ele tinha sido avisado."),
        ("Elas haviam estado lá.", "Elas tinham estado lá."),
        ("Haviam dito que sim.", "Tinham dito que sim."),
        ("HAVIA SIDO AVISADO", "TINHA SIDO AVISADO"),
        ("Havia sido avisado.", "Tinha sido avisado."),
        ("Houveram ganho o prémio.", "Tiveram ganho o prémio."),
        ("Havíamos feito o bolo.", "Tínhamos feito o bolo."),
        ("Se houvéssemos ido, saberíamos.", "Se tivéssemos ido, saberíamos."),
        ("Ele havia pedido ajuda.", "Ele tinha pedido ajuda."),
        ("Eles haviam pedido ajuda.", "Eles tinham pedido ajuda."),
        ("Ele havia estado lá.", "Ele tinha estado lá."),
        ("Ele havia chegado tarde.", "Ele tinha chegado tarde."),
        ("Não o havia visto.", "Não o tinha visto."),
        ("Havia-o visto ontem.", "Tinha-o visto ontem."),
        ("Havia-se esquecido do jantar.", "Tinha-se esquecido do jantar."),
        ("Haviam-se esquecido do jantar.", "Tinham-se esquecido do jantar."),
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
        "A havia visto ontem.",
        "",
    ],
)
def test_text_without_the_rule_is_unchanged(text):
    assert convert_grammar(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text",
    [
        "Havia pedido de ajuda.",
        "Havia sentido naquilo.",
        "Houve resultado?",
        "Haja cuidado!",
        "Se houver interessado, avisa.",
        "Havia posto de gasolina.",
        "Houve feriado.",
        "Havia mercado ao sábado.",
        "Houve estado de sítio.",
        "Havia gasto excessivo.",
        "Havia dito popular.",
        "Havia marido e mulher.",
        "Havia lado bom.",
        "Havia gelado na mesa.",
    ],
)
def test_existential_haver_before_a_noun_is_unchanged(text):
    assert convert_grammar(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text",
    [
        "Havia já chegado quando liguei.",
        "Já havia saído quando liguei.",
        "Se houvesse sabido, teria vindo.",
        "Depois de haver feito tudo, saiu.",
        "Havendo terminado, saiu.",
        "Quando houver terminado, avisa.",
    ],
)
def test_third_person_haver_without_a_cue_stays_as_written(text):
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
        "Ele havia pedido ajuda.",
        "Havia-o visto ontem.",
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


@pytest.mark.parametrize(
    "text",
    [
        "Para ele havia pedido de sobra.",
        "Com ela houve resultado.",
        "Entre nós havia sentido de humor.",
        "Para você haverá mercado.",
        "Sem eles haveria mercado.",
        "Para nós houve resultado.",
        "Contra ela havia resultado.",
        "Sobre você haverá pedido.",
        "E eu? Havia pedido de mais.",
        "Ele, havia pedido.",
    ],
)
def test_pronoun_after_a_preposition_or_punctuation_is_not_a_cue(text):
    assert convert_grammar(text, "pt-BR", "pt-PT") == text


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Ele já havia saído.", "Ele já tinha saído."),
        ("Para ele, ela havia sido clara.", "Para ele, ela tinha sido clara."),
    ],
)
def test_cue_after_a_preposition_or_punctuation_still_converts(text, expected):
    assert convert_grammar(text, "pt-BR", "pt-PT") == expected


@pytest.mark.xfail(
    strict=True,
    reason="desacordo_ortografico#200: plural existential haver before a bare noun",
)
def test_plural_existential_haver_before_a_bare_noun_is_unchanged():
    assert convert_grammar("Houveram resultado e festa.", "pt-BR", "pt-PT") == "Houveram resultado e festa."


@pytest.mark.parametrize(
    "text, expected",
    [
        ("{ele} havia sido avisado.", "{ele} tinha sido avisado."),
        ("Ele {havia} sido avisado.", "Ele {havia} sido avisado."),
        ("Ele havia {sido} avisado.", "Ele havia {sido} avisado."),
        ("Ele {havia pedido} ajuda.", "Ele {havia pedido} ajuda."),
        ("{ele} havia pedido ajuda.", "{ele} havia pedido ajuda."),
    ],
)
def test_template_slots_are_not_converted_nor_cues(text, expected):
    assert convert_grammar(text, "pt-BR", "pt-PT") == expected
