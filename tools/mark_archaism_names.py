"""Set ``"name": true`` on the tugalex archaism rows of ``data/spelling.json`` that can spell a given name.

A row can spell a name when its modern value is a given name in the Wikidata given-name
list (CC0, as tugalex ``given_names.csv.gz`` exports it). Such a row that is also in
``Lexicon().wordset`` gets ``"common": true`` too; the word set holds some names, so
``common`` over-marks. The script edits the rows in place, line by line, and keeps the
file layout. ``tools/build_spelling_table.py --given-names`` runs the same step. Run it
offline:

    python tools/mark_archaism_names.py /path/to/given_names.csv.gz
"""
import csv
import gzip
import re
import sys
from pathlib import Path
from typing import Dict, Set, Union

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


def with_keys(row: Dict[str, Union[str, bool]], keys: Dict[str, bool]) -> Dict[str, Union[str, bool]]:
    """``row`` with ``keys`` placed before ``source``, where the table writes them."""
    out = {k: v for k, v in row.items() if k not in ("name", "common", "source")}
    return {**out, **keys, "source": row["source"]}


def main(names_path: str) -> None:
    names = read_names(names_path)
    words = Lexicon().wordset
    lines = TABLE.read_text(encoding="utf-8").split("\n")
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
    TABLE.write_text("\n".join(lines), encoding="utf-8")
    print(f"archaism rows in: {seen}; marked name: {marked}; also common: {len(common)}")
    for line in common:
        print("common:", line)


if __name__ == "__main__":
    main(sys.argv[1])
