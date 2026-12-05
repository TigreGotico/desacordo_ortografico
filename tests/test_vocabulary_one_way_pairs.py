"""A pair that tugalex marks ``"direction": "br-to-pt"`` converts only from pt-BR."""
import pytest
import tugalex

from desacordo_ortografico import convert_vocabulary
from desacordo_ortografico import vocabulary

ONE_WAY = {"br": "sorvete", "pt": "gelado", "pos": "nome masculino", "status": "ruled", "direction": "br-to-pt"}


@pytest.fixture
def one_way_pair(monkeypatch):
    pairs = [p for p in tugalex.variant_pairs() if p["br"] != "sorvete"] + [ONE_WAY]
    monkeypatch.setattr(tugalex, "variant_pairs", lambda: pairs)
    vocabulary._table.cache_clear()
    yield
    vocabulary._table.cache_clear()


def test_one_way_pair_converts_from_pt_br(one_way_pair):
    assert convert_vocabulary("Quero dois sorvetes.", "pt-BR", "pt-PT") == "Quero dois gelados."


@pytest.mark.parametrize("text", ["O café está gelado.", "Comi um gelado.", "Dois chás gelados."])
def test_one_way_pair_is_left_alone_from_pt_pt(one_way_pair, text):
    assert convert_vocabulary(text, "pt-PT", "pt-BR") == text


def test_two_way_pairs_still_convert_from_pt_pt(one_way_pair):
    assert convert_vocabulary("O autocarro chegou.", "pt-PT", "pt-BR") == "O ônibus chegou."
