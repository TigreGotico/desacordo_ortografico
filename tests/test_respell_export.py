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


BR_EDGES = [("br_1971", "ao1990-br"), ("ao1990-br", "br_1971")]


@pytest.fixture(scope="module", params=BR_EDGES, ids=lambda e: f"{e[0]}->{e[1]}")
def br(request):
    lex = get_lexicon()
    fragment, left_out = respell.build(lex, request.param)
    out = {w for words in left_out.values() for w in words}
    return request.param, fragment, left_out, [w for w in respell.scope(lex, request.param) if w not in out]


def test_the_default_edge_is_pt_pt(built):
    assert built[0] == respell.build(get_lexicon(), (respell.SOURCE, respell.TARGET))[0]
    assert built[0]["langs"] == ["pt-PT"] and built[0]["respell"]["rewrite"] is respell.REWRITE


def test_a_br_fragment_gives_the_convert_output_of_every_word_in_scope(br):
    edge, fragment, _, exported = br
    wrong = [(w, respell.apply(fragment, w)) for w in exported
             if respell.apply(fragment, w) != convert(w, *edge).casefold()]
    assert fragment["langs"] == ["pt-BR"]
    assert len(exported) > 3000
    assert wrong == []


def test_a_br_words_row_is_one_lowercase_token_that_changes(br):
    for key, value in br[1]["respell"]["words"].items():
        assert key == key.casefold() and value == value.casefold() and key != value
        assert not respell._SPLIT.search(key) and not respell._SPLIT.search(value)


def test_each_br_rewrite_row_cites_a_line_of_the_saved_ao1990_text():
    for row in respell.REWRITE_BR:
        assert "acordo-ortografico-1990-portal.md" in row["source"] and ", line " in row["source"]


# AO1990 Base XIV 1º (frequentar, tranquilo), Base IX 3º (assembleia, heroico),
# Base IX 7º (leem), 8º (voo), 9º (para), Base I 3º (mülleriano keeps the trema).
@pytest.mark.parametrize("old, new", [
    ("freqüentar", "frequentar"), ("tranqüilo", "tranquilo"), ("assembléia", "assembleia"),
    ("heróico", "heroico"), ("herói", "herói"), ("lêem", "leem"), ("vôo", "voo"),
    ("pára", "para"), ("mülleriano", "mülleriano"),
])
def test_the_br_fragment_respells_the_cited_examples(old, new):
    fragment = respell.build(get_lexicon(), ("br_1971", "ao1990-br"))[0]
    assert respell.apply(fragment, old) == (old if new == old.casefold() else new)


@pytest.mark.parametrize("old", ["freqüentar", "tranqüilo", "assembléia", "heróico", "lêem", "vôo"])
def test_the_br_rewrite_rows_alone_give_the_convert_output(old):
    """build() would hide a wrong rewrite row behind words rows; read the rows alone."""
    rows_only = {"respell": {"words": {}, "rewrite": respell.REWRITE_BR}}
    assert respell.apply(rows_only, old) == convert(old, "br_1971", "ao1990-br")


def test_the_backward_fragment_has_no_rule_and_counts_what_it_cannot_restore():
    fragment, left_out = respell.build(get_lexicon(), ("ao1990-br", "br_1971"))
    assert fragment["respell"]["rewrite"] == []
    assert "pára" in left_out["ambiguous-differential"]
    assert respell.apply(fragment, "para") == "para"
    assert "aguentar" in left_out["ambiguous-trema"] and "guerra" in left_out["ambiguous-trema"]
    assert "ideia" not in left_out["ambiguous-accent"]  # a table row: idéia
    assert respell.apply(fragment, "ideia") == "idéia"
    assert [u for u in fragment["unsupported"] if u.startswith("ambiguous-differential")] == [
        f"ambiguous-differential: {respell.UNSUPPORTED_BACK['ambiguous-differential']} "
        f"({len(left_out['ambiguous-differential'])} words)"]


def test_an_unknown_edge_raises():
    with pytest.raises(ValueError):
        respell.build(get_lexicon(), ("pt_1973", "ao1990-br"))


@pytest.mark.parametrize("edge", BR_EDGES, ids=lambda e: f"{e[0]}->{e[1]}")
def test_a_br_fragment_compiles_and_reads_alike_in_orthography2ipa(edge):
    compiler = pytest.importorskip("orthography2ipa.ir.compiler")
    if not hasattr(compiler, "merge_respell_fragments"):
        pytest.skip("the installed orthography2ipa has no respell part (o2i#2898)")
    from orthography2ipa.ir import layout
    from orthography2ipa.ir.interpreter import Interpreter

    lex = get_lexicon()
    fragment, left_out = respell.build(lex, edge)
    out = {w for words in left_out.values() for w in words}
    exported = [w for w in respell.scope(lex, edge) if w not in out]
    interpreter = Interpreter(layout.encode(compiler.build_ir("pt-BR", fragments=[fragment])))
    assert [w for w in exported if interpreter.respell(w) != respell.apply(fragment, w)] == []
