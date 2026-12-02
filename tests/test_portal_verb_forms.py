"""The verb forms whose spelling AO1990 changes, from the ILTEC Portal da Língua Portuguesa.

Source: Portal da Língua Portuguesa, "Vocabulário de Mudança: Formas verbais cuja grafia
muda" (Papers: portal-novoacordo-formas.html). Each row is (forma antiga, verbo, forma
nova); a forma nova cell can hold two valid forms ("antedemos, antedêmos").

AO1990 Base X 7º (Papers: acordo-ortografico-1990-portal.md, line 92) covers the -gúe and
-qúe rows: "Os verbos *arguir* e *redarguir* prescindem do acento agudo na vogal
tónica/tônica grafada *u* nas formas rizotónicas/rizotônicas: *arguo, arguis, argui,
arguem* [...] Os verbos do tipo de *aguar, apaniguar, apaziguar, apropinquar, averiguar,
desaguar, enxaguar, obliquar, delinquir* e afins [...] (a exemplo de [...] *averigue,
averigues, averigue, averiguem; enxague, enxagues, enxague, enxaguem*". The Base is the
same for both norms.

Three Portal rows are left out, because their forma nova cell is no AO1990 change of its
forma antiga: circunvêem -> "circumveem" (n -> m), desapazigúes -> "dezapazigues" (s -> z,
and the verb cell reads "dezapaziguar"), desprovêem -> "deproveem" (the s is gone).
"""
import pytest

from desacordo_ortografico import convert

PORTAL_ROWS = [
    ("abóio", "aboiar", ("aboio",)),
    ("abóias", "aboiar", ("aboias",)),
    ("abóiam", "aboiar", ("aboiam",)),
    ("abóie", "aboiar", ("aboie",)),
    ("abóies", "aboiar", ("aboies",)),
    ("abóiem", "aboiar", ("aboiem",)),
    ("adeqúe", "adequar", ("adeque",)),
    ("adeqúes", "adequar", ("adeques",)),
    ("agúe", "aguar", ("ague",)),
    ("agúes", "aguar", ("agues",)),
    ("antedêem", "antedar", ("antedeem",)),
    ("antedêmos", "antedar", ("antedemos", "antedêmos",)),
    ("antevêem", "antever", ("anteveem",)),
    ("apanigúe", "apaniguar", ("apanigue",)),
    ("apanigúes", "apaniguar", ("apanigues",)),
    ("apazigúe", "apaziguar", ("apazigue",)),
    ("apazigúes", "apaziguar", ("apazigues",)),
    ("apropinqúe", "apropinquar", ("apropinque",)),
    ("apropinqúes", "apropinquar", ("apropinques",)),
    ("atregúe", "atreguar", ("atregue",)),
    ("atregúes", "atreguar", ("atregues",)),
    ("averigúe", "averiguar", ("averigue",)),
    ("averigúes", "averiguar", ("averigues",)),
    ("bóio", "boiar", ("boio",)),
    ("bóias", "boiar", ("boias",)),
    ("bóiam", "boiar", ("boiam",)),
    ("bóie", "boiar", ("boie",)),
    ("bóies", "boiar", ("boies",)),
    ("bóiem", "boiar", ("boiem",)),
    ("coliqúe", "coliquar", ("colique",)),
    ("coliqúes", "coliquar", ("coliques",)),
    ("combóio", "comboiar", ("comboio",)),
    ("combóias", "comboiar", ("comboias",)),
    ("combóiam", "comboiar", ("comboiam",)),
    ("combóie", "comboiar", ("comboie",)),
    ("combóies", "comboiar", ("comboies",)),
    ("combóiem", "comboiar", ("comboiem",)),
    ("contigúe", "contiguar", ("contigue",)),
    ("contigúes", "contiguar", ("contigues",)),
    ("crêem", "crer", ("creem",)),
    ("dêem", "dar", ("deem",)),
    ("deliqúe", "deliquar", ("delique",)),
    ("deliqúes", "deliquar", ("deliques",)),
    ("dêmos", "dar", ("demos", "dêmos",)),
    ("desagúe", "desaguar", ("desague",)),
    ("desagúes", "desaguar", ("desagues",)),
    ("desambigúe", "desambiguar", ("desambigue",)),
    ("desambigúes", "desambiguar", ("desambigues",)),
    ("desapazigúe", "desapaziguar", ("desapazigue",)),
    ("descrêem", "descrer", ("descreem",)),
    ("desdêem", "desdar", ("desdeem",)),
    ("desdêmos", "desdar", ("desdemos", "desdêmos",)),
    ("deslingúe", "deslinguar", ("deslingue",)),
    ("deslingúes", "deslinguar", ("deslingues",)),
    ("enjóio", "enjoiar", ("enjoio",)),
    ("enjóias", "enjoiar", ("enjoias",)),
    ("enjóiam", "enjoiar", ("enjoiam",)),
    ("enjóie", "enjoiar", ("enjoie",)),
    ("enjóies", "enjoiar", ("enjoies",)),
    ("enjóiem", "enjoiar", ("enjoiem",)),
    ("entrevêem", "entrever", ("entreveem",)),
    ("enxagúe", "enxaguar", ("enxague",)),
    ("enxagúes", "enxaguar", ("enxagues",)),
    ("fragúe", "fraguar", ("frague",)),
    ("fragúes", "fraguar", ("fragues",)),
    ("incrêem", "increr", ("increem",)),
    ("lêem", "ler", ("leem",)),
    ("malingúe", "malinguar", ("malingue",)),
    ("malingúes", "malinguar", ("malingues",)),
    ("mingúe", "minguar", ("mingue",)),
    ("mingúes", "minguar", ("mingues",)),
    ("obliqúe", "obliquar", ("oblique",)),
    ("obliqúes", "obliquar", ("obliques",)),
    ("pára", "parar", ("para",)),
    ("pazigúe", "paziguar", ("pazigue",)),
    ("pazigúes", "paziguar", ("pazigues",)),
    ("péla", "pelar", ("pela",)),
    ("pélas", "pelar", ("pelas",)),
    ("pélo", "pelar", ("pelo",)),
    ("prevêem", "prever", ("preveem",)),
    ("provêem", "prover", ("proveem",)),
    ("redêem", "redar", ("redeem",)),
    ("redêmos", "redar", ("redemos", "redêmos",)),
    ("rêem", "rer", ("reem",)),
    ("relêem", "reler", ("releem",)),
    ("reprovêem", "reprover", ("reproveem",)),
    ("revêem", "rever", ("reveem",)),
    ("sobreagúe", "sobreaguar", ("sobreague",)),
    ("sobreagúes", "sobreaguar", ("sobreagues",)),
    ("treslêem", "tresler", ("tresleem",)),
    ("vêem", "ver", ("veem",)),
]

NORMS = [("pt_1973", "ao1990-pt"), ("br_1971", "ao1990-br")]


@pytest.mark.parametrize("old_norm, new_norm", NORMS)
@pytest.mark.parametrize("old, verb, new", PORTAL_ROWS)
def test_portal_verb_form_takes_its_ao1990_spelling(old, verb, new, old_norm, new_norm):
    assert convert(old, old_norm, new_norm) in new


@pytest.mark.parametrize("old_norm, new_norm", NORMS)
@pytest.mark.parametrize("old, new", [
    ("argúis", "arguis"), ("argúi", "argui"), ("argúem", "arguem"),
    ("redargúi", "redargui"), ("averigúem", "averiguem"), ("enxagúem", "enxaguem"),
])
def test_base_x_7_examples(old, new, old_norm, new_norm):
    """AO1990 Base X 7º: "arguo, arguis, argui, arguem" and "averigue, averigues, averigue,
    averiguem; enxague, enxagues, enxague, enxaguem"."""
    assert convert(f"Que eles {old}.", old_norm, new_norm) == f"Que eles {new}."
