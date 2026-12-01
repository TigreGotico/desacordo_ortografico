"""The pt_1973 -> ao1990-pt respell fragment (o2i IR v1, section 3.2.1)."""
import pytest

from desacordo_ortografico import respell
from desacordo_ortografico.convert import convert
from desacordo_ortografico.lexicon import get_lexicon


@pytest.fixture(scope="module")
def built():
    return respell.build(get_lexicon())


@pytest.fixture(scope="module")
def exported(built):
    left_out = {w for words in built[1].values() for w in words}
    return [w for w in respell.scope(get_lexicon()) if w not in left_out]


def test_the_fragment_gives_the_convert_output_of_every_word_in_scope(built, exported):
    fragment = built[0]
    wrong = [(w, respell.apply(fragment, w)) for w in exported
             if respell.apply(fragment, w) != convert(w, respell.SOURCE, respell.TARGET).casefold()]
    assert len(exported) > 9000
    assert wrong == []


def test_the_rewrite_rows_need_no_row_that_keeps_a_word(built):
    """A rewrite row that changes a word convert() keeps would need a words row w -> w."""
    assert [k for k, v in built[0]["respell"]["words"].items() if k == v] == []


def test_a_words_row_is_one_lowercase_token(built):
    for key, value in built[0]["respell"]["words"].items():
        assert key == key.casefold() and value == value.casefold()
        assert not respell._SPLIT.search(key) and not respell._SPLIT.search(value)


def test_the_hyphen_lexical_rows_are_left_out(built):
    fragment, left_out = built
    assert "hei-de" in left_out["hyphen-lexical"]
    assert "hei-de" not in fragment["respell"]["words"]


# AO1990 Base IV 1º b (ação, ótimo), Base IX 3º (ideia, jiboia; herói keeps its accent),
# Base IX (voo, leem), Base XIV 1º (aguentar; mülleriano keeps the trema).
@pytest.mark.parametrize("old, new", [
    ("acção", "ação"), ("Óptimo", "ótimo"), ("idéia", "ideia"), ("jibóias", "jiboias"),
    ("herói", "herói"), ("vôo", "voo"), ("lêem", "leem"), ("agüentar", "aguentar"),
    ("mülleriano", "mülleriano"),
])
def test_the_fragment_respells_the_cited_examples(built, old, new):
    assert respell.apply(built[0], old) == (old if new == old.casefold() else new)


def test_the_fragment_compiles_and_reads_alike_in_orthography2ipa(built, exported):
    compiler = pytest.importorskip("orthography2ipa.ir.compiler")
    if not hasattr(compiler, "merge_respell_fragments"):
        pytest.skip("the installed orthography2ipa has no respell part (o2i#2898)")
    from orthography2ipa.ir import layout
    from orthography2ipa.ir.interpreter import Interpreter

    fragment = built[0]
    interpreter = Interpreter(layout.encode(compiler.build_ir("pt-PT", fragments=[fragment])))
    assert [w for w in exported if interpreter.respell(w) != respell.apply(fragment, w)] == []
