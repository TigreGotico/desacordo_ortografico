"""The 1911 reform keeps mm and nn where the prefix em- or en- joins m or n.

Formulário Ortográfico de 1911, VII: "Nenhuma consoante se duplicará no interior ou fim de
vocábulo, senão quando a pronunciação assim o exija, o que só acontece com rr, ss, mm, nn,
como nas seguintes palavras: carro, cassa, emmalar, ennegrecer." XX prints "ennodoar".
Cândido de Figueiredo, Novo Diccionário da Língua Portuguesa (1913), in the 1911 spelling,
has the headwords Emmagrecer, Emmalar, Emmoldurar, Ennegrecer, Ennobrecer and Ennodoar.
Acordo Ortográfico de 1945, Base XII: "não se admitem, quanto à escrita normal, as
sequências mm e nn, as quais se reduzem, respectivamente, a m e a n: [...] emagrecer,
emoldurar, enegrecer, enobrecer, e não emmagrecer, emmoldurar, ennegrecer, ennobrecer". The
Pequeno Vocabulário Ortográfico of 1943 lists each single-consonant form as "emalar, v.".
"""
import pytest

from desacordo_ortografico import convert, detect

KEPT = [("emmalar", "emalar"), ("ennegrecer", "enegrecer"), ("ennodoar", "enodoar"),
        ("emmagrecer", "emagrecer"), ("emmoldurar", "emoldurar"), ("ennobrecer", "enobrecer")]
LATER = ["pt_1945", "br_1943", "pt_1973", "br_1971", "ao1990-pt", "ao1990-br"]


@pytest.mark.parametrize("form,modern", KEPT)
def test_1911_keeps_the_double_consonant(form, modern):
    assert convert(form, "etymological", "reforma_1911") == form


@pytest.mark.parametrize("form,modern", KEPT)
@pytest.mark.parametrize("target", LATER)
def test_later_norms_write_one_consonant(form, modern, target):
    assert convert(form, "etymological", target) == modern
    assert convert(form, "reforma_1911", target) == modern


@pytest.mark.parametrize("form,in_1911,later", [
    ("emmalou", "emmalou", "emalou"),
    ("emmalaram", "emmalaram", "emalaram"),
    ("ennodoava", "ennodoava", "enodoava"),
    ("emmoldurou", "emmoldurou", "emoldurou"),
])
def test_regular_forms_of_a_listed_ar_verb(form, in_1911, later):
    assert convert(form, "etymological", "reforma_1911") == in_1911
    assert convert(form, "etymological", "pt_1945") == later
    assert convert(form, "reforma_1911", "ao1990-pt") == later
    assert convert(form, "reforma_1911", "br_1943") == later


@pytest.mark.parametrize("old,new", [
    ("anno", "ano"), ("commum", "comum"), ("immenso", "imenso"), ("connosco", "connosco"),
    ("immergir", "imergir"), ("innovação", "inovação"),
])
def test_other_double_consonants_are_as_before_in_1911(old, new):
    assert convert(old, "etymological", "reforma_1911") == new


@pytest.mark.parametrize("modern,in_1911", [(modern, form) for form, modern in KEPT])
@pytest.mark.parametrize("source", LATER)
def test_backward_pass_restores_the_1911_form(modern, in_1911, source):
    assert convert(modern, source, "reforma_1911") == in_1911


def test_sentence():
    text = "Vou emmalar a roupa e ennegrecer o muro."
    assert convert(text, "etymological", "reforma_1911") == text
    assert convert(text, "etymological", "ao1990-pt") == "Vou emalar a roupa e enegrecer o muro."


def test_detect_reads_the_modern_forms_as_before():
    assert detect("Vou emalar a roupa e enegrecer o muro.").era.value == "ao1990"
