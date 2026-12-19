import glob
import sys
from collections import Counter
from pathlib import Path

from app.ingestion.parser import parse_judgment

year = sys.argv[1] if len(sys.argv) > 1 else "2023"
results = []
for f in sorted(glob.glob(f"data/processed/{year}/*.txt")):
    r = parse_judgment(Path(f).read_text(encoding="utf-8"))
    results.append((Path(f).name, r))

print(Counter(r["quality"] for _, r in results))
print("\nworst 8 (name, quality, first, last, found):")
bad = sorted(results, key=lambda x: (x[1]["quality"] == "good", x[1]["found"]))
for name, r in bad[:8]:
    print(name, r["quality"], r["first"], r["last"], r["found"])
