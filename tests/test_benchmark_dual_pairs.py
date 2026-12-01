"""The benchmark scorer credits only the two VOLP forms of one ao1990-br dual."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "run_benchmark", Path(__file__).parent.parent / "benchmark" / "run_benchmark.py")
bench = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bench)


def test_two_real_words_are_not_one_dual():
    # eletrônio (a particle) and eletrônico (electronic) are different words.
    assert not bench._same_token("eletrônio", "eletrônico", "ao1990-br")


def test_capitalised_dual_gets_credit():
    assert bench._same_token("Facto", "fato", "ao1990-br")
    assert bench._same_token("Fato,", "facto,", "ao1990-br")


def test_lowercase_dual_gets_credit():
    assert bench._same_token("facto", "fato", "ao1990-br")


def test_different_punctuation_gets_no_credit():
    assert not bench._same_token("facto,", "fato.", "ao1990-br")
