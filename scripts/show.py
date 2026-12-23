import sys

import psycopg

from app.ingestion.loader import db_url

cite = sys.argv[1]
with psycopg.connect(db_url()) as conn:
    head = conn.execute(
        "SELECT id, title, decision_date FROM cases WHERE neutral_citation = %s", (cite,)
    ).fetchone()
    if not head:
        sys.exit("no such case")
    print(head[1], head[2], "\n")
    rows = conn.execute(
        "SELECT para_no, text FROM paragraphs WHERE case_id = %s ORDER BY para_no", (head[0],)
    )
    for n, t in rows:
        print(f"[{n}] {t}\n")
