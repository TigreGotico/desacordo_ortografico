import unicodedata

import pytest

from desacordo_ortografico.mwl import (
    ADENDA,
    CONVENCAO_1999,
    PRE_CONVENCAO,
    convert_mwl,
    detect_mwl,
    label_mwl,
)


def test_label_ids_are_the_operator_approved_ids():
    assert {PRE_CONVENCAO, CONVENCAO_1999, ADENDA} == {
        "mwl-pre-convencao",
        "mwl-convencao-1999",
        "mwl-adenda",
    }
    assert "mwl-adenda-2000" not in {PRE_CONVENCAO, CONVENCAO_1999, ADENDA}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("A muôrte de l home.", CONVENCAO_1999),
        ("A muorte de l home.", ADENDA),
        ("Tiêrra i puôrta.", CONVENCAO_1999),
        ("Tierra i puorta.", ADENDA),
        ("nuôsso", CONVENCAO_1999),
        ("mirandês", None),
        ("mirandés", None),
        ("pòca", PRE_CONVENCAO),
        # No word-specific pre-Convenção list is used. Only the sourced
        # general grave-accent and rising-diphthong rules determine these labels.
        ("nôusso", None),
        ("bôusso", None),
        ("bitôsso", None),
        ("fuòral", PRE_CONVENCAO),
        ("suòlo", PRE_CONVENCAO),
        ("diêra", CONVENCAO_1999),
        ("fúran", None),
        ("ua lhéngua.", None),
    ],
)
def test_detect_mwl_uses_spelling_evidence(text, expected):
    assert detect_mwl(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("A muôrte de l home.", CONVENCAO_1999),
        ("pòca", PRE_CONVENCAO),
    ],
)
def test_detect_mwl_normalizes_nfd_input(text, expected):
    assert detect_mwl(unicodedata.normalize("NFD", text)) == expected


def test_label_mwl_returns_one_label_per_sentence():
    labeled = label_mwl("A muôrte de l home. A muorte de l home.\npòca")
    assert [text for text, _label in labeled] == [
        "A muôrte de l home.",
        "A muorte de l home.",
        "pòca",
    ]
    assert [label for _text, label in labeled] == [
        CONVENCAO_1999,
        ADENDA,
        PRE_CONVENCAO,
    ]


def test_label_mwl_normalizes_nfd_input():
    text = unicodedata.normalize("NFD", "A muôrte de l home.")
    assert label_mwl(text) == [("A muôrte de l home.", CONVENCAO_1999)]


def test_pre_convencao_is_flag_only():
    assert detect_mwl("pòca") == PRE_CONVENCAO
    with pytest.raises(ValueError, match="flag-only"):
        convert_mwl("pòca", PRE_CONVENCAO, ADENDA)
