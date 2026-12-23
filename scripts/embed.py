import psycopg
from pgvector.psycopg import register_vector

from app.ingestion.loader import db_url
from app.retrieval.embeddings import embed_passages

BATCH = 64

with psycopg.connect(db_url()) as conn:
    register_vector(conn)
    rows = conn.execute(
        "SELECT id, text FROM paragraphs WHERE embedding IS NULL ORDER BY id"
    ).fetchall()
    print(len(rows), "paragraphs to embed")
    for i in range(0, len(rows), BATCH):
        chunk = rows[i : i + BATCH]
        vecs = embed_passages([t for _, t in chunk])
        with conn.cursor() as cur:
            cur.executemany(
                "UPDATE paragraphs SET embedding = %s WHERE id = %s",
                [(v, pid) for v, (pid, _) in zip(vecs, chunk)],
            )
        conn.commit()
        print(f"{i + len(chunk)}/{len(rows)}", end="\r")
print("\ndone")