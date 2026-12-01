"""benchmark/publish_hf.py: the parallel set rebuilt from the Hub with ``--from-hub``.

The Hub rows below are lines of ``parallel.jsonl`` of TigreGotico/desacordo_ortografico at
revision 7049ddd. Their ao1990_br cells write fracturado and fracturada. The VOLP lists
"fraturar v. | fracturar v." as one word, and AO1990 Base IV 1.º c) gives the dual to the
participle too, so ao1990-br keeps each form as written: the rebuild takes the br_1971
forms fraturado and fraturada. The VOLP lists "fato s.m. | facto s.m." as one word, so the ao1990_br cell keeps
the br_1971 form fato.
"""
import importlib.util
import json
import sys
import types
from pathlib import Path

import pytest

from desacordo_ortografico import convert

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "benchmark" / "publish_hf.py"
REPO = "TigreGotico/desacordo_ortografico"
SHA = "7049ddd38d85dfc6596120b5fdba40f04886a2ec"

HUB_LINES = [
    "{\"id\": \"s01\", \"source\": \"authored\", \"features\": [\"digraph-ph\", \"digraph-th\"], \"etymological\": \"A pharmacia do theatro vendia fósforos.\", \"pt_1973\": \"A farmácia do teatro vendia fósforos.\", \"ao1990_pt\": \"A farmácia do teatro vendia fósforos.\", \"br_1971\": \"A farmácia do teatro vendia fósforos.\", \"ao1990_br\": \"A farmácia do teatro vendia fósforos.\"}",
    "{\"id\": \"p04-037\", \"source\": \"authored\", \"features\": [\"digraph-ph\", \"nasal-vowel\"], \"etymological\": \"A lympha drenou a inflamação do braço fracturado do génio.\", \"pt_1973\": \"A linfa drenou a inflamação do braço fracturado do génio.\", \"ao1990_pt\": \"A linfa drenou a inflamação do braço fraturado do génio.\", \"br_1971\": \"A linfa drenou a inflamação do braço fraturado do gênio.\", \"ao1990_br\": \"A linfa drenou a inflamação do braço fracturado do gênio.\"}",
    "{\"id\": \"d12352\", \"source\": \"derived\", \"features\": [\"dual-facto\", \"silent-ct\"], \"etymological\": \"O facto de o granito estar tão fracturado torna a escalada nesta parede particularmente exigente.\", \"pt_1973\": \"O facto de o granito estar tão fracturado torna a escalada nesta parede particularmente exigente.\", \"ao1990_pt\": \"O facto de o granito estar tão fraturado torna a escalada nesta parede particularmente exigente.\", \"br_1971\": \"O fato de o granito estar tão fraturado torna a escalada nesta parede particularmente exigente.\", \"ao1990_br\": \"O facto de o granito estar tão fracturado torna a escalada nesta parede particularmente exigente.\"}",
    "{\"id\": \"d12560\", \"source\": \"derived\", \"features\": [\"dual-facto\", \"silent-ct\"], \"etymological\": \"O facto de a rocha ser tão fracturada tornava cada pegada incerta e cada apoio duvidoso.\", \"pt_1973\": \"O facto de a rocha ser tão fracturada tornava cada pegada incerta e cada apoio duvidoso.\", \"ao1990_pt\": \"O facto de a rocha ser tão fraturada tornava cada pegada incerta e cada apoio duvidoso.\", \"br_1971\": \"O fato de a rocha ser tão fraturada tornava cada pegada incerta e cada apoio duvidoso.\", \"ao1990_br\": \"O facto de a rocha ser tão fracturada tornava cada pegada incerta e cada apoio duvidoso.\"}",
    "{\"id\": \"d22210\", \"source\": \"derived\", \"features\": [\"br-diphthong-accent\", \"silent-ct\"], \"etymological\": \"O osso sesamóide do polegar foi fracturado durante o jogo de basquetebol.\", \"pt_1973\": \"O osso sesamóide do polegar foi fracturado durante o jogo de basquetebol.\", \"ao1990_pt\": \"O osso sesamoide do polegar foi fraturado durante o jogo de basquetebol.\", \"br_1971\": \"O osso sesamóide do polegar foi fraturado durante o jogo de basquetebol.\", \"ao1990_br\": \"O osso sesamoide do polegar foi fracturado durante o jogo de basquetebol.\"}",
    "{\"id\": \"d22271\", \"source\": \"derived\", \"features\": [\"silent-ct\"], \"etymological\": \"Foi necessário traccionar a perna fracturada antes de a imobilizar com gesso.\", \"pt_1973\": \"Foi necessário traccionar a perna fracturada antes de a imobilizar com gesso.\", \"ao1990_pt\": \"Foi necessário tracionar a perna fraturada antes de a imobilizar com gesso.\", \"br_1971\": \"Foi necessário tracionar a perna fraturada antes de a imobilizar com gesso.\", \"ao1990_br\": \"Foi necessário tracionar a perna fracturada antes de a imobilizar com gesso.\"}",
]

#: The ao1990_br cell of each row after the rebuild.
EXPECTED_AO1990_BR = {
    "s01": "A farmácia do teatro vendia fósforos.",
    "p04-037": "A linfa drenou a inflamação do braço fraturado do gênio.",
    "d12352": "O fato de o granito estar tão fraturado torna a escalada nesta parede particularmente exigente.",
    "d12560": "O fato de a rocha ser tão fraturada tornava cada pegada incerta e cada apoio duvidoso.",
    "d22210": "O osso sesamoide do polegar foi fraturado durante o jogo de basquetebol.",
    "d22271": "Foi necessário tracionar a perna fraturada antes de a imobilizar com gesso.",
}


class StubApi:
    def __init__(self, hub_file, head=SHA):
        self.hub_file, self.head, self.calls = hub_file, head, []

    def dataset_info(self, repo_id, revision=None):
        self.calls.append(("dataset_info", repo_id, revision))
        return types.SimpleNamespace(sha=self.head)

    def hf_hub_download(self, repo_id, filename, *, repo_type=None, revision=None):
        self.calls.append(("hf_hub_download", repo_id, filename, revision))
        return str(self.hub_file)

    def upload_folder(self, *, repo_id, folder_path, repo_type=None, commit_message=None,
                      parent_commit=None, allow_patterns=None):
        self.calls.append(("upload_folder", repo_id, parent_commit, tuple(allow_patterns)))
        self.sent = {p.name: p.read_bytes() for p in Path(folder_path).iterdir()
                     if p.name in allow_patterns}


def _module(monkeypatch, api):
    monkeypatch.setitem(sys.modules, "huggingface_hub",
                        types.SimpleNamespace(HfApi=lambda: api, hf_hub_download=api.hf_hub_download))
    spec = importlib.util.spec_from_file_location("publish_hf", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(monkeypatch, api, argv):
    module = _module(monkeypatch, api)
    monkeypatch.setattr(sys, "argv", ["publish_hf.py", *argv])
    module.main()


@pytest.fixture
def hub_file(tmp_path):
    path = tmp_path / "hub" / "parallel.jsonl"
    path.parent.mkdir()
    path.write_text("".join(line + "\n" for line in HUB_LINES), encoding="utf-8")
    return path


def _read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


# "VOLP: fraturar v. | fracturar v."; AO1990 Base IV 1.º c): the participle keeps the dual.
@pytest.mark.parametrize("text, era", [
    ("fracturado", "br_1971"), ("fracturada", "br_1971"),
    ("fraturado", "br_1971"), ("fraturada", "br_1971"),
    ("foi fracturado", "pt_1973"), ("a perna fracturada", "pt_1973"),
])
def test_the_participle_of_the_dual_fracturar_stays_toward_ao1990_br(text, era):
    assert convert(text, era, "ao1990-br") == text


def test_from_hub_dry_run_fixes_the_hub_rows_and_uploads_nothing(monkeypatch, tmp_path, hub_file):
    api = StubApi(hub_file)
    out = tmp_path / "out"
    _run(monkeypatch, api, ["--from-hub", "7049ddd", "--dry-run", str(out)])
    rows = _read(out / "parallel.jsonl")
    assert {r["id"]: r["ao1990_br"] for r in rows} == EXPECTED_AO1990_BR
    hub = [json.loads(line) for line in HUB_LINES]
    for old, new in zip(hub, rows):
        assert {k: v for k, v in old.items() if k != "ao1990_br"} == {k: v for k, v in new.items() if k != "ao1990_br"}
    assert json.loads((out / "revisions.json").read_text(encoding="utf-8")) == {REPO: SHA}
    assert "6 sentences" in (out / "README.md").read_text(encoding="utf-8")
    assert (out / "sisters.jsonl").read_bytes() == (ROOT / "benchmark" / "silver_sisters.jsonl").read_bytes()
    assert ("dataset_info", REPO, "7049ddd") in api.calls
    assert ("hf_hub_download", REPO, "parallel.jsonl", SHA) in api.calls
    assert not [c for c in api.calls if c[0] == "upload_folder"]


def test_flatten_unflatten_round_trip(monkeypatch, hub_file):
    module = _module(monkeypatch, StubApi(hub_file))
    flat = [json.loads(line) for line in HUB_LINES]
    assert module.flatten_parallel(module.unflatten_parallel(flat)) == flat


def test_upload_sends_the_dry_run_on_its_revision(monkeypatch, tmp_path, hub_file):
    out = tmp_path / "out"
    _run(monkeypatch, StubApi(hub_file), ["--from-hub", SHA, "--dry-run", str(out)])
    api = StubApi(hub_file)
    _run(monkeypatch, api, ["--upload", "--base", str(out)])
    assert api.calls[-1] == ("upload_folder", REPO, SHA, ("parallel.jsonl", "sisters.jsonl", "README.md"))
    assert api.sent == {n: (out / n).read_bytes() for n in ("parallel.jsonl", "sisters.jsonl", "README.md")}


def test_upload_refuses_when_the_head_moved(monkeypatch, tmp_path, hub_file):
    out = tmp_path / "out"
    _run(monkeypatch, StubApi(hub_file), ["--from-hub", SHA, "--dry-run", str(out)])
    api = StubApi(hub_file, head="f" * 40)
    with pytest.raises(SystemExit):
        _run(monkeypatch, api, ["--upload", "--base", str(out)])
    assert not [c for c in api.calls if c[0] == "upload_folder"]
