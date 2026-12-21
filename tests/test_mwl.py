import json
from pathlib import Path

import pytest

import desacordo_ortografico
from desacordo_ortografico.mwl import convert_mwl


CONVENCAO = "mwl-convencao-1999"
ADENDA = "mwl-adenda"


@pytest.mark.parametrize(
    ("source", "target"),
    [
        ("fiêrro", "fierro"),
        ("fuônte", "fuonte"),
        ("muôrte", "muorte"),
        ("puôrta", "puorta"),
        ("tiêmpo", "tiempo"),
        ("tiêrra", "tierra"),
        ("yê", "ye"),
    ],
)
def test_sourced_adenda_rows_convert(source, target):
    assert convert_mwl(source, CONVENCAO, ADENDA) == target


def test_conversion_preserves_case_and_punctuation():
    assert convert_mwl(
        "Tiêrra i puôrta. MUÔRTE! Muôrte?", CONVENCAO, ADENDA
    ) == "Tierra i puorta. MUORTE! Muorte?"


@pytest.mark.parametrize(
    "word",
    [
        # The 34 phone-changing probe rows contain these 31 distinct forms.
        "avô",
        "correspondência",
        "câmara",
        "mirandês",
        "português",
        "circunstância",
        "consonânticos",
        "defrência",
        "dê",
        "existência",
        "francês",
        "hispânicas",
        "idêntico",
        "idênticos",
        "influência",
        "inglês",
        "iê",
        "leonês",
        "lê",
        "permanência",
        "persistência",
        "referência",
        "românicas",
        "sendinês",
        "tendência",
        "tuôrtio",
        "uô",
        "êguia",
        "êreas",
        "û",
        "ûl",
    ],
)
def test_unsourced_circumflex_forms_pass_through(word):
    assert convert_mwl(word, CONVENCAO, ADENDA) == word


@pytest.mark.parametrize(
    "word",
    ["fuôrte", "ourriêta", "buôno", "yêrba", "abiêspra"],
)
def test_candidates_without_both_source_attestations_pass_through(word):
    assert convert_mwl(word, CONVENCAO, ADENDA) == word


def test_other_spellings_and_the_optional_til_pass_through():
    text = "muerte coraçon coração ũa algũa dũa ningũa niũa ua algua"
    assert convert_mwl(text, CONVENCAO, ADENDA) == text


def test_pre_convencao_and_unknown_pairs_are_not_converted():
    with pytest.raises(ValueError, match="flag-only"):
        convert_mwl("pòca", "mwl-pre-convencao", ADENDA)
    with pytest.raises(ValueError, match="unsupported Mirandese conversion"):
        convert_mwl("muôrte", ADENDA, CONVENCAO)


def test_mwl_table_exists_and_every_row_has_boolean_curation_and_sources():
    path = Path(desacordo_ortografico.__file__).parent / "data" / "mwl.json"
    assert path.exists()
    table = json.loads(path.read_text(encoding="utf-8"))
    assert table["_about"]
    assert table["_sources"]
    assert table["rows"]
    for row in table["rows"]:
        assert set(row) == {"form", "value", "source", "curated"}
        assert isinstance(row["curated"], bool)
        assert row["form"] and row["value"]
        assert "Convenção" in row["source"]
        assert "scrita.md" in row["source"]
        assert row["source"] in table["_sources"]
