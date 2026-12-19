import sys
from pathlib import Path

from app.ingestion.parser import PARA, clean, longest_chain

name = sys.argv[1]
text = clean(Path(f"data/processed/2023/{name}").read_text(encoding="utf-8"))
cands = [(int(m.group(1)), m.start(), m.end()) for m in PARA.finditer(text)]
chain = longest_chain(cands)
start = chain[0][1]
print("chain starts at para", chain[0][0])
print("---- 700 chars before ----")
print(text[max(0, start - 700):start])
print("---- first 200 chars of chain ----")
print(text[start:start + 200])
