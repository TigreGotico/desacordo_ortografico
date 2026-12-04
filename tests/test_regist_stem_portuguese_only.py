"""The registr-/regist- stem rule converts Portuguese words only.

The stem rule changes the spelling of a Portuguese verb, noun or adjective of the
registar/registrar family. An English word that starts with the same letters keeps its
spelling in both directions.
"""
import pytest

from desacordo_ortografico import convert

PT = "ao1990-pt"
BR = "ao1990-br"


@pytest.mark.parametrize("text", [
    "The register shows registered users.",
    "Please register",
    "Registrations",
    "registering",
    "registry",
    "Registry",
    "registrant",
    "registers",
    "registration",
    "registrar's",
])
def test_english_stays_pt_to_br(text):
    assert convert(text, PT, BR) == text


@pytest.mark.parametrize("text", [
    "The register shows registered users.",
    "Please register",
    "Registrations",
    "registering",
    "registry",
    "Registry",
    "registrant",
    "registers",
    "registration",
    "registrar's",
])
def test_english_stays_br_to_pt(text):
    assert convert(text, BR, PT) == text


@pytest.mark.parametrize("br, pt", [
    ("registraríamos", "registaríamos"),
    ("registrá-lo", "registá-lo"),
    ("registrou-se", "registou-se"),
    ("registrável", "registável"),
    ("registração", "registação"),
    ("REGISTRAR", "REGISTAR"),
    ("registrassem", "registassem"),
    ("registrem", "registem"),
])
def test_portuguese_br_to_pt(br, pt):
    assert convert(br, BR, PT) == pt


@pytest.mark.parametrize("pt, br", [
    ("registaríamos", "registraríamos"),
    ("registá-lo", "registrá-lo"),
    ("registou-se", "registrou-se"),
    ("registável", "registrável"),
    ("registação", "registração"),
    ("REGISTAR", "REGISTRAR"),
    ("registassem", "registrassem"),
    ("registem", "registrem"),
])
def test_portuguese_pt_to_br(pt, br):
    assert convert(pt, PT, BR) == br


@pytest.mark.parametrize("br, pt", [
    ("registrou-o", "registou-o"), ("registrou-a", "registou-a"), ("registraram-na", "registaram-na"),
    ("registram-nos", "registam-nos"), ("Registramo-nos", "Registamo-nos"), ("registrámo-lo", "registámo-lo"),
    ("registrá-lo-ei", "registá-lo-ei"), ("registral", "registal"), ("registrinho", "registinho"),
])
def test_every_portuguese_tail_converts(br, pt):
    assert convert(br, BR, PT) == pt
    assert convert(pt, PT, BR) == br
