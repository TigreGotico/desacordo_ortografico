"""euro-região joins at pt-PT AO1990, and goes back with its hyphen.

AO1990 Base XVI 2.º a): "Nas formações em que o prefixo ou falso prefixo termina em vogal e o
segundo elemento começa por r ou s, devendo estas consoantes duplicar-se". Priberam:
"eurorregião (eu·ror·re·gi·ão) nome feminino ... Origem: euro- + região", and the entry
eurorregional with "políticas públicas eurorregionais". The VOP has no entry. The plural
follows the last element: Priberam's eurorregional entry writes the plural of região as
"reúne regiões", so euro-regiões joins to eurorregiões.
"""
import pytest

from desacordo_ortografico import convert

PAIRS = [
    ("A euro-região do norte.", "A eurorregião do norte."),
    ("O fundo euro-regional.", "O fundo eurorregional."),
    ("As políticas euro-regionais.", "As políticas eurorregionais."),
    ("As euro-regiões do norte.", "As eurorregiões do norte."),
]


@pytest.mark.parametrize("old, new", PAIRS)
def test_euro_regiao_joins_at_ao1990_pt(old, new):
    assert convert(old, "pt_1973", "ao1990-pt") == new


@pytest.mark.parametrize("old, new", PAIRS)
def test_eurorregiao_goes_back_with_its_hyphen_at_pt_1973(old, new):
    assert convert(new, "ao1990-pt", "pt_1973") == old


def test_euro_africano_keeps_its_hyphen_at_ao1990_pt():
    assert convert("O euro-africano.", "pt_1973", "ao1990-pt") == "O euro-africano."
