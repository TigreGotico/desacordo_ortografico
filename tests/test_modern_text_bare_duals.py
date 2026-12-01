"""The bare form of a dual stays as written under the tugaphone feature groups.

AO1990 Base IV 1.º c) leaves the choice between the two forms to the writer ("facto e fato,
sector e setor ... caracteres e carateres"), and the feature groups of the tugaphone spelling
step leave out `volp` and `silent-cp`, the two features that choose one form. So modern text
that writes the bare form keeps it, and a speaker reads the consonant that the writer
wrote. The silver selection of test_modern_text_unchanged.py holds only rows whose pre-1990
cell equals the AO1990 cell, and the AO1990 cell of a dual writes the c/p form, so those
rows fall out. This file pins each bare form.

pt-BR, each form its own entry of the VOLP (ABL), saved in Papers under
Languages/Portuguese/Orthography and Dictionaries/:
"fato s.m." (abl-volp-fato-query.json) and "facto s.m." (abl-volp-facto-query.json);
"ótimo adj. s.m. interj." (abl-volp-otimo-query.json) and "óptimo adj. s.m. interj."
(abl-volp-optimo-query.json); "contato s.m." (abl-volp-contato-query.json) and "contacto s.m."
(abl-volp-contacto-query.json); "setor (ô) s.m." (abl-volp-setor-query.json) and "sector (ô)
s.m." (abl-volp-sector-query.json); "eletrônico adj." (abl-volp-eletronico-query.json) and
"electrônico adj." (abl-volp-electronico-query.json).

pt-PT, the VOP (Portal da Língua Portuguesa), same folder:
lemma 117204 "setor - nome masculino ... variante AO : sector"
(portal-vop_setor-PT_lemma117204.html) and lemma 47603 "sector ... variante AO de : setor"
(portal-vop_sector-PT_lemma47603.html); lemma 87085 "caráter - nome masculino ... variante
AO : carácter ( Portugal)" (portal-vop_carater-PT_lemma87085.html) and lemma 48215 "carácter -
nome masculino ... plural caracteres ... variante AO de : caráter"
(portal-vop_caracter-PT_lemma48215.html); lemma 35619 "acupuntura - nome feminino ...
variante AO : acupunctura" (portal-vop_acupuntura-PT_lemma35619.html) and lemma 106786
"acupunctura ... variante AO de : acupuntura" (portal-vop_acupunctura-PT_lemma106786.html).

With every feature, a form that the vocabulary of the target records as valid stays as
written too.
"""
import pytest

from desacordo_ortografico import convert

PT_GROUP = frozenset({"1911-word-map", "trema", "ao-map-consonant", "base-iv",
                      "initial-sc", "ao-map-diacritic"})
BR_GROUP = frozenset({"1911-word-map", "base-iv", "initial-sc", "ptbr-divergence",
                      "hyphen-lexical"})

# bare form, then the form with the consonant
BR_DUALS = [
    ("O fato é ótimo.", "O facto é óptimo."),
    ("O contato com o setor eletrônico.", "O contacto com o sector electrônico."),
    ("Os fatos, os setores e os contatos eletrônicos.", "Os factos, os sectores e os contactos electrônicos."),
]
PT_DUALS = [
    ("O setor tem o caráter da acupuntura.", "O sector tem o carácter da acupunctura."),
    ("Os setores e os caracteres.", "Os sectores e os caracteres."),
]


@pytest.mark.parametrize("source", ["etymological", "br_1971"])
@pytest.mark.parametrize("bare, _full", BR_DUALS)
def test_br_group_keeps_the_bare_dual(bare, _full, source):
    assert convert(bare, source, "ao1990-br", features=BR_GROUP) == bare


@pytest.mark.parametrize("source", ["etymological", "pt_1973"])
@pytest.mark.parametrize("bare, _full", PT_DUALS)
def test_pt_group_keeps_the_bare_dual(bare, _full, source):
    assert convert(bare, source, "ao1990-pt", features=PT_GROUP) == bare


@pytest.mark.parametrize("bare, _full", BR_DUALS)
def test_a_valid_bare_dual_stays_with_every_feature_toward_pt_br(bare, _full):
    assert convert(bare, "br_1971", "ao1990-br") == bare


@pytest.mark.parametrize("bare, _full", PT_DUALS)
def test_a_valid_bare_dual_stays_with_every_feature_toward_pt_pt(bare, _full):
    assert convert(bare, "pt_1973", "ao1990-pt") == bare


# "coletar v. | colectar v." and "inseto s.m. | insecto s.m." in the VOLP
# (TigreGotico/desacordo_ortografico#116)
@pytest.mark.parametrize("source", ["ao1990-pt", "br_1971"])
@pytest.mark.parametrize("text", ["Vamos coletar os dados.", "O inseto voou."])
def test_a_bare_volp_dual_stays_toward_pt_br(text, source):
    assert convert(text, source, "ao1990-br") == text


def test_a_dual_with_the_consonant_in_the_source_keeps_it():
    assert convert("O sector e o carácter.", "pt_1973", "ao1990-pt") == "O sector e o carácter."
    assert convert("O facto electrônico.", "etymological", "ao1990-br") == "O facto electrônico."


# The quote of each row ends with a note of the data file, after the two VOLP entries:
# "tática s.f. | táctica s.f.", "extrativo adj. | extractivo adj. s.m.", "eletrocutado adj. |
# electrocutado adj. s.m.", "dislético adj. | disléctico adj. s.m."
# (data/volp_ao1990_br.json, TigreGotico/desacordo_ortografico#116)
@pytest.mark.parametrize("text", ["A tática do time.", "O setor extrativo.",
                                  "O homem eletrocutado.", "O aluno dislético."])
def test_a_volp_dual_with_a_data_note_stays_toward_pt_br(text):
    assert convert(text, "br_1971", "ao1990-br") == text


# A note on a reading inside the VOLP text: "cético adj. s.m. | céptico adj. s.m.
# "descrente"; cf. séptico", "extrato s.m. "retirado de algo"; cf. estrato | extracto s.m."
def test_a_volp_note_on_a_reading_gives_no_dual():
    assert convert("O cético.", "br_1971", "ao1990-br") == "O céptico."
    assert convert("O extrato.", "br_1971", "ao1990-br") == "O extracto."


# "VOLP: fraturar v. | fracturar v." (data/volp_ao1990_br.json): the bare participle stays
@pytest.mark.parametrize("word", ["fraturado", "fraturada"])
def test_the_bare_participle_of_a_dual_verb_stays(word):
    assert convert(word, "br_1971", "ao1990-br") == word
