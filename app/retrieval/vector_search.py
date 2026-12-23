import psycopg
from pgvector.psycopg import register_vector

from app.ingestion.loader import db_url
from app.retrieval.embeddings import embed_query

SQL = """
SELECT c.neutral_citation, p.para_no, p.text, p.embedding <=> %s AS dist
FROM paragraphs p JOIN cases c ON c.id = p.case_id
WHERE p.embedding IS NOT NULL
ORDER BY p.embedding <=> %s
LIMIT %s
"""


def search(query: str, k: int = 10):
    q = embed_query(query)
    with psycopg.connect(db_url()) as conn:
        register_vector(conn)
        return conn.execute(SQL, (q, q, k)).fetchall()