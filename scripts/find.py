import sys

import psycopg

from app.ingestion.loader import db_url

q = " ".join(sys.argv[1:])
sql = """
SELECT c.neutral_citation, p.para_no, left(p.text, 220)
FROM paragraphs p JOIN cases c ON c.id = p.case_id
WHERE p.tsv @@ websearch_to_tsquery('english', %s)
ORDER BY ts_rank(p.tsv, websearch_to_tsquery('english', %s)) DESC LIMIT 8
"""
with psycopg.connect(db_url()) as conn:
    for cite, para, text in conn.execute(sql, (q, q)).fetchall():
        print(cite, para, text, "\n")
