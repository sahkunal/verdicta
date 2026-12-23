import json

from app.retrieval.vector_search import search

rows = [json.loads(line) for line in open("eval/gold.jsonl") if line.strip()]
rows = [r for r in rows if r["answerable"]]

hit5 = 0
rr = 0.0
for r in rows:
    gold = {(c, p) for c, p in r["gold"]}
    results = search(r["q"], 10)
    ranks = [i for i, (c, p, _, _) in enumerate(results, 1) if (c, p) in gold]
    if ranks and ranks[0] <= 5:
        hit5 += 1
    if ranks:
        rr += 1 / ranks[0]

n = len(rows)
print(f"dense only: n={n}  Recall@5={hit5 / n:.2f}  MRR={rr / n:.2f}")