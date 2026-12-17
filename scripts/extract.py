import csv
import re
import sys
import tarfile
from pathlib import Path

import pymupdf

BAIL = re.compile(r"\bbail\b", re.I)
ANTICIPATORY = re.compile(r"anticipatory\s+bail", re.I)
KEEP_MIN_BAIL = 5      # keep judgments mentioning "bail" at least this often
TEXT_MIN_CPP = 300     # chars per page below this = probably scanned


def main(year: int) -> None:
    tar_path = Path(f"data/raw/tar/{year}_english.tar")
    out_dir = Path(f"data/processed/{year}")
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []

    with tarfile.open(tar_path) as t:
        for m in t:
            if not m.isfile() or not m.name.endswith(".pdf"):
                continue
            path = m.name.removesuffix("_EN.pdf")
            data = t.extractfile(m).read()
            try:
                doc = pymupdf.open(stream=data, filetype="pdf")
                pages = [p.get_text() for p in doc]
            except Exception as e:  # corrupt PDF
                rows.append(dict(path=path, pages=0, chars=0, cpp=0,
                                 bail=0, anticipatory=0, status=f"error:{type(e).__name__}"))
                continue

            text = "\n".join(pages)
            n_pages = max(len(pages), 1)
            cpp = len(text) / n_pages
            bail = len(BAIL.findall(text))
            antic = len(ANTICIPATORY.findall(text))
            status = "ok" if cpp >= TEXT_MIN_CPP else "no_text"

            if status == "ok" and bail >= KEEP_MIN_BAIL:
                (out_dir / f"{path}.txt").write_text(text, encoding="utf-8")

            rows.append(dict(path=path, pages=len(pages), chars=len(text),
                             cpp=round(cpp), bail=bail, anticipatory=antic, status=status))

    stats = Path(f"data/processed/{year}_stats.csv")
    with open(stats, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    ok = [r for r in rows if r["status"] == "ok"]
    print(f"total PDFs:        {len(rows)}")
    print(f"no extractable text: {sum(r['status'] == 'no_text' for r in rows)}")
    print(f"errors:            {sum(r['status'].startswith('error') for r in rows)}")
    for n in (1, 5, 10, 20):
        print(f"bail >= {n:<3}       {sum(r['bail'] >= n for r in ok)}")
    print(f"'anticipatory bail' >= 1: {sum(r['anticipatory'] >= 1 for r in ok)}")
    print(f"saved texts:       {len(list(out_dir.glob('*.txt')))} -> {out_dir}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
