"""Set ``"name": true`` on the tugalex archaism rows of ``data/spelling.json`` that can spell a given name.

A row can spell a name when its modern value is a given name in the Wikidata given-name
list (CC0, as tugalex ``given_names.csv.gz`` exports it). Such a row that is also in
``Lexicon().wordset`` gets ``"common": true`` too; the word set holds some names, so
``common`` over-marks. The script edits the rows in place, line by line, and keeps the
file layout. Run it offline:

    python tools/mark_archaism_names.py /path/to/given_names.csv.gz
"""
import csv
import gzip
import re
import sys
from pathlib import Path

from desacordo_ortografico.lexicon import Lexicon

TABLE = Path(__file__).resolve().parent.parent / "desacordo_ortografico" / "data" / "spelling.json"
ROW = re.compile(r'"value": "([^"]+)", "curated": (true|false), "source": "tugalex archaisms\.csv')


def main(names_path: str) -> None:
    with gzip.open(names_path, "rt", encoding="utf-8") as f:
        names = {row["name"].lower() for row in csv.DictReader(f)}
    words = Lexicon().wordset
    lines = TABLE.read_text(encoding="utf-8").split("\n")
    seen = marked = 0
    common = []
    for i, line in enumerate(lines):
        m = ROW.search(line)
        if not m or '"name": true' in line:
            continue
        seen += 1
        value = m.group(1).lower()
        if value not in names:
            continue
        keys = '"name": true, '
        if value in words:
            keys += '"common": true, '
            common.append(line.strip())
        lines[i] = line.replace('"source": "tugalex archaisms.csv', keys + '"source": "tugalex archaisms.csv', 1)
        marked += 1
    TABLE.write_text("\n".join(lines), encoding="utf-8")
    print(f"archaism rows in: {seen}; marked name: {marked}; also common: {len(common)}")
    for line in common:
        print("common:", line)


if __name__ == "__main__":
    main(sys.argv[1])
