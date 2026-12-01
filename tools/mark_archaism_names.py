"""Set ``"name": true`` on the tugalex archaism rows of ``data/spelling.json`` that can spell a given name.

A row can spell a name when its modern value is a given name in the Wikidata given-name
list (CC0, as tugalex ``given_names.csv.gz`` exports it). Such a row that is also in
``Lexicon().wordset`` gets ``"common": true`` too; the word set holds some names, so
``common`` over-marks. The script edits the table in place, line by line, and keeps the
file layout. It also adds the marker sentence to ``_about`` and the Wikidata entry to
``_sources`` when they are missing. Run it offline:

    python tools/mark_archaism_names.py /path/to/given_names.csv.gz [TABLE]
"""
import csv
import gzip
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set

from desacordo_ortografico.lexicon import Lexicon

TABLE = Path(__file__).resolve().parent.parent / "desacordo_ortografico" / "data" / "spelling.json"
ROW = re.compile(r'"value": "([^"]+)", "curated": (true|false), "source": "tugalex archaisms\.csv')
ARCHAISMS = "tugalex archaisms.csv"
SOURCE = "Wikidata given names (CC0), via tugalex given_names.csv"
ABOUT = (
    "name is true on a tugalex archaism row whose value is a Wikidata given name: the form can "
    "spell a name, and a caller decides by context (for example a capital letter) whether to keep "
    "it as written, as AO1990 Base XXI 1 allows for the spelling of a name in a signature. common "
    "is true on such a row whose value is also in the desacordo word set. The word set holds some "
    "names too (luís, catarina, marta), so common over-marks. tools/mark_archaism_names.py sets "
    "both keys. The default conversion does not read them."
)


def read_names(path: str) -> Set[str]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return {row["name"].lower() for row in csv.DictReader(f)}


def marker_keys(value: str, names: Set[str], words: Set[str]) -> Dict[str, bool]:
    """The keys that the archaism row with ``value`` gets."""
    value = value.lower()
    if value not in names:
        return {}
    return {"name": True, "common": True} if value in words else {"name": True}


def add_about_and_source(lines: List[str]) -> None:
    """Add :data:`ABOUT` to the ``_about`` line and :data:`SOURCE` after the archaisms
    entry of ``_sources``, where they are missing. The table writes one key or item per line."""
    about = next(i for i, line in enumerate(lines) if line.startswith('  "_about": '))
    if json.dumps(ABOUT, ensure_ascii=False)[1:-1] not in lines[about]:
        lines[about] = lines[about][:-2] + " " + json.dumps(ABOUT, ensure_ascii=False)[1:] + ","
    source = f"    {json.dumps(SOURCE, ensure_ascii=False)},"
    if source not in lines:
        lines.insert(lines.index(f"    {json.dumps(ARCHAISMS)},") + 1, source)


def main(names_path: str, table: Path = TABLE) -> None:
    names = read_names(names_path)
    words = Lexicon().wordset
    lines = table.read_text(encoding="utf-8").split("\n")
    add_about_and_source(lines)
    seen = marked = 0
    common = []
    for i, line in enumerate(lines):
        m = ROW.search(line)
        if not m or '"name": true' in line:
            continue
        seen += 1
        keys = marker_keys(m.group(1), names, words)
        if not keys:
            continue
        text = "".join(f'"{k}": true, ' for k in keys)
        if "common" in keys:
            common.append(line.strip())
        lines[i] = line.replace(f'"source": "{ARCHAISMS}', text + f'"source": "{ARCHAISMS}', 1)
        marked += 1
    table.write_text("\n".join(lines), encoding="utf-8")
    print(f"archaism rows in: {seen}; marked name: {marked}; also common: {len(common)}")
    for line in common:
        print("common:", line)


if __name__ == "__main__":
    main(sys.argv[1], *(Path(p) for p in sys.argv[2:3]))
