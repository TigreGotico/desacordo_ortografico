"""Capitals that AO1990 sets or keeps, against the ILTEC Portal Novo Acordo lists
(Papers/Languages/Portuguese/Orthography and Dictionaries/portal-novoacordo-*.html)."""
import pytest

from desacordo_ortografico import convert

OLD = {"pt": "pt_1973", "br": "br_1971"}
NEW = {"pt": "ao1990-pt", "br": "ao1990-br"}


# portal-novoacordo-pe-{a,s,d,e,f,b,i,p,v}.html: Abril -> abril, Setembro -> setembro,
# Dezembro -> dezembro, Estio -> estio, Fulano -> fulano, Beltrano -> beltrano,
# Inverno -> inverno, Primavera -> primavera, Verão -> verão, Sicrano -> sicrano.
# AO1990 Base XIX 1º b: "Nos nomes dos dias, meses, estações do ano: segunda-feira;
# outubro; primavera".
@pytest.mark.parametrize("variety", ["pt", "br"])
@pytest.mark.parametrize("old, new", [
    ("Abril", "abril"), ("Setembro", "setembro"), ("Dezembro", "dezembro"),
    ("Estio", "estio"), ("Inverno", "inverno"), ("Primavera", "primavera"),
    ("Verão", "verão"), ("Fulano", "fulano"), ("Beltrano", "beltrano"),
    ("Sicrano", "sicrano"),
])
def test_headword_takes_ao1990_lowercase(variety, old, new):
    assert convert(old, OLD[variety], NEW[variety]) == new


def test_season_and_person_lowercase_inside_a_sentence():
    assert convert("no Estio, disse o Fulano", "pt_1973", "ao1990-pt") == "no estio, disse o fulano"


# 1945 Acordo, Base XXXIX: "os nomes pertencentes ao calendário [...] escrevem-se todos
# com maiúscula inicial [...] Abril, [...] Outono, Primavera"; Base XL: "Fulano, Sicrano,
# Beltrano [...] Quando, porém, um destes vocábulos é sinónimo de indivíduo [...] esse
# fulano; aquela fulana; um fulano qualquer".
@pytest.mark.parametrize("new, old", [
    ("abril", "Abril"), ("estio", "Estio"), ("verão", "Verão"), ("fulano", "Fulano"),
    ("em setembro e no inverno", "em Setembro e no Inverno"),
    ("aquela fulana", "aquela fulana"),
])
def test_pt_1945_capitalises_calendar_names(new, old):
    assert convert(new, "ao1990-pt", "pt_1973") == old


# Formulário Ortográfico de 1943, 49. 3.º, Observação: "Os nomes dos meses devem
# escrever-se com inicial minúscula: janeiro, fevereiro, março, abril [...]".
@pytest.mark.parametrize("text", ["abril", "em setembro e no inverno", "fulano"])
def test_br_1943_keeps_lowercase(text):
    assert convert(text, "ao1990-br", "br_1971") == text


# Base XV drops the hyphens; the Portal gives the proper noun with its capital
# (portal-novoacordo-{all,pe,pb}-*.html, data/locution_names.json).
@pytest.mark.parametrize("variety", ["pt", "br"])
@pytest.mark.parametrize("old, new", [
    ("bálsamo-do-canadá", "bálsamo do Canadá"),
    ("fogo-de-bengala", "fogo de Bengala"),
    ("febre-de-malta", "febre de Malta"),
    ("dança-de-são-vito", "dança de São Vito"),
    ("arco-de-deus", "arco de Deus"),
    ("pão-por-Deus", "pão por Deus"),
])
def test_locution_keeps_proper_noun_capital(variety, old, new):
    assert convert(old, OLD[variety], NEW[variety]) == new


def test_locution_capital_inside_a_sentence():
    text = "Comprou tinta-da-china e fogo-de-bengala."
    assert convert(text, "pt_1973", "ao1990-pt") == "Comprou tinta da China e fogo de Bengala."
