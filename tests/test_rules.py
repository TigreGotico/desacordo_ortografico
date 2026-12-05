import pytest

from desacordo_ortografico.rules import (
    ao1990_accents,
    grave_1971,
    months,
    nasal,
    prefixes,
    reform_1911,
    tokens,
    trema,
)


class TestReform1911Digraphs:
    @pytest.mark.parametrize(
        "old,new",
        [
            ("theatro", "teatro"),
            ("orthographia", "ortografia"),
            ("rhetorica", "retorica"),
            ("lyrio", "lirio"),
            ("estylo", "estilo"),
            ("phosphoro", "fosforo"),
        ],
    )
    def test_digraphs(self, old, new):
        assert reform_1911.reform_1911_digraphs(old) == new

    # 1911 replaced ⟨ch⟩ "com valor de [k]" by ⟨c⟩; this rule takes ⟨ch⟩ before r, l, n or th
    @pytest.mark.parametrize(
        "old,new",
        [
            ("christianismo", "cristianismo"),
            ("chloro", "cloro"),
            ("technica", "tecnica"),
            ("ichthyologia", "ictiologia"),
            ("synchronizacao", "sincronizacao"),
        ],
    )
    def test_ch_before_a_consonant_is_c(self, old, new):
        assert reform_1911.reform_1911_digraphs(old) == new

    @pytest.mark.parametrize("word", ["chave", "chuva", "bach", "chimica", "sandwichs", "utrecht",
                                      "richmond", "schmerz", "schreiber"])
    def test_ch_of_other_sounds_stays(self, word):
        assert reform_1911.reform_1911_digraphs(word) == word


class TestNasalVowel:
    @pytest.mark.parametrize(
        "pt,br",
        [
            ("antónio", "antônio"),
            ("fenómeno", "fenômeno"),
            ("género", "gênero"),
            ("económico", "econômico"),
            ("tónico", "tônico"),
        ],
    )
    def test_pt_to_br(self, pt, br):
        assert nasal.nasal_vowel_to_br(pt) == br

    @pytest.mark.parametrize(
        "pt,br",
        [
            ("antónio", "antônio"),
            ("fenómeno", "fenômeno"),
            ("género", "gênero"),
        ],
    )
    def test_br_to_pt(self, pt, br):
        assert nasal.nasal_vowel_to_pt(br) == pt

    @pytest.mark.parametrize("word", ["também", "parabéns", "armazém", "ninguém", "porém"])
    def test_oxytone_em_untouched(self, word):
        # oxytones in -ém/-éns are identical in both norms; the rule must not touch them
        assert nasal.nasal_vowel_to_br(word) == word


class TestAO1990Accents:
    @pytest.mark.parametrize(
        "old,new",
        [
            ("idéia", "ideia"),
            ("assembléia", "assembleia"),
            ("heróico", "heroico"),
            ("jibóia", "jiboia"),
            ("vôo", "voo"),
            ("enjôo", "enjoo"),
            ("lêem", "leem"),
            ("vêem", "veem"),
            ("crêem", "creem"),
        ],
    )
    def test_drop(self, old, new):
        assert ao1990_accents.ao1990_drop_accents(old) == new

    @pytest.mark.parametrize("word", ["herói", "anéis", "papéis", "faróis", "céu", "constrói"])
    def test_oxytone_diphthong_kept(self, word):
        # word-final stressed diphthongs keep their accent under AO1990
        assert ao1990_accents.ao1990_drop_accents(word) == word

    @pytest.mark.parametrize(
        "old,new",
        [
            # Base IX 3º lists assembleia, ideia and jiboia
            ("assembléia", "assembleia"),
            ("idéia", "ideia"),
            ("jibóia", "jiboia"),
            ("jibóias", "jiboias"),
            # Base IX 3º lists alcaloide and paranoico
            ("alcalóide", "alcaloide"),
            ("paranóico", "paranoico"),
            # Base IX 3º with Base XV 1º: the paroxytone part of a compound
            ("assembléia-geral", "assembleia-geral"),
        ],
    )
    def test_paroxytone_diphthong_dropped(self, old, new):
        assert ao1990_accents.ao1990_drop_diphthong_accent(old) == new

    @pytest.mark.parametrize(
        "word",
        [
            # Base XI 1º b): an apparent proparoxytone in -eo or -ea. The VOP lists
            # alantóideo (a·lan·tói·de·o) with alantóidea, and mastóideo (mas·tói·de·o).
            "alantóideo",
            "alantóidea",
            "alantóideos",
            "mastóideo",
            "mastóideas",
            # Base XI 1º b): -io; the VOP lists einstéinio
            "einstéinio",
            # Base XI 1º a): a real proparoxytone, des-trói-e-res, the plural of the
            # destróier that the ABL VOLP lists
            "destróieres",
            # Base XV 1º: each part keeps its own stress, and these parts are oxytones
            "rói-rói",
            "ascídia-de-anéis-brancos",
            "trinta-réis-antártico",
        ],
    )
    def test_non_paroxytone_diphthong_kept(self, word):
        assert ao1990_accents.ao1990_drop_diphthong_accent(word) == word


class TestTrema:
    @pytest.mark.parametrize(
        "old,new",
        [("freqüência", "frequência"), ("lingüiça", "linguiça"), ("qüinqüênio", "quinquênio")],
    )
    def test_trema(self, old, new):
        assert trema.ao1990_drop_trema(old) == new


class TestSubtonicGrave:
    @pytest.mark.parametrize(
        "old,new",
        [("sòmente", "somente"), ("cafèzinho", "cafezinho"), ("sòzinho", "sozinho")],
    )
    def test_strip(self, old, new):
        assert grave_1971.strip_subtonic_grave(old) == new

    def test_crasis_a_preserved(self):
        assert grave_1971.strip_subtonic_grave("à") == "à"
        assert grave_1971.strip_subtonic_grave("àquela") == "àquela"


class TestHyphenRS:
    @pytest.mark.parametrize(
        "old,new",
        [
            ("anti-religioso", "antirreligioso"),
            ("auto-retrato", "autorretrato"),
            ("contra-senha", "contrassenha"),
            ("micro-sistema", "microssistema"),
            ("ultra-romântico", "ultrarromântico"),
        ],
    )
    def test_double(self, old, new):
        assert prefixes.ao1990_hyphen_rs(old) == new

    def test_noun_compound_untouched(self):
        # 'guarda-sol' is a noun+noun compound, not prefix+base; must keep its hyphen
        assert prefixes.ao1990_hyphen_rs("guarda-sol") == "guarda-sol"


class TestMonths:
    def test_lowercase_midsentence(self):
        assert months.recase_months("Em Janeiro e em Agosto", "ao1990") == "Em janeiro e em agosto"

    def test_capitalise_midsentence(self):
        assert months.recase_months("em janeiro choveu", "pt") == "em Janeiro choveu"

    def test_sentence_initial_kept_capital(self):
        # a month opening the sentence stays capitalised in every norm
        assert months.recase_months("Janeiro foi frio.", "ao1990") == "Janeiro foi frio."
        assert months.recase_months("Janeiro foi frio.", "pt") == "Janeiro foi frio."

    def test_non_month_untouched(self):
        assert months.recase_months("Lisboa em Maio", "ao1990") == "Lisboa em maio"
        assert months.recase_months("Lisboa é bonita", "ao1990") == "Lisboa é bonita"


class TestApplyToWords:
    def test_preserves_case_title(self):
        out = tokens.apply_to_words("Pharmacia", reform_1911.reform_1911_digraphs)
        assert out == "Farmacia"

    def test_preserves_case_upper(self):
        out = tokens.apply_to_words("THEATRO", reform_1911.reform_1911_digraphs)
        assert out == "TEATRO"

    def test_preserves_punctuation(self):
        out = tokens.apply_to_words("theatro, pharmacia!", reform_1911.reform_1911_digraphs)
        assert out == "teatro, farmacia!"

    def test_hyphenated_word_is_single_token(self):
        assert tokens.words("anti-religioso e gato") == ["anti-religioso", "e", "gato"]
