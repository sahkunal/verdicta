import os
import re
from pathlib import Path

import httpx
import pandas as pd
import psycopg
from dotenv import load_dotenv

from app.ingestion.parser import parse_judgment

BASE = "https://indian-supreme-court-judgments.s3.amazonaws.com"
BENCH = re.compile(r"\[([^\]]{5,200}?),\s*JJ?\.\s*\]")


def db_url() -> str:
    load_dotenv()
    return os.environ["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")


def get_meta(year: int) -> pd.DataFrame:
    p = Path(f"data/raw/meta/{year}.parquet")
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        r = httpx.get(
            f"{BASE}/metadata/parquet/year={year}/metadata.parquet",
            follow_redirects=True,
            timeout=60,
        )
        r.raise_for_status()
        p.write_bytes(r.content)
    return pd.read_parquet(p).drop_duplicates("path").set_index("path")


def bench_size(raw: str) -> int | None:
    m = BENCH.search(raw[:4000])
    if not m:
        return None
    names = re.split(r",\s*|\s+AND\s+", m.group(1))
    return len([n for n in names if n.strip()])


def _s(v):
    return None if pd.isna(v) else str(v)


def load_year(year: int) -> None:
    meta = get_meta(year)
    files = sorted(Path(f"data/processed/{year}").glob("*.txt"))
    cases = paras = skipped = 0

    with psycopg.connect(db_url()) as conn:
        for f in files:
            raw = f.read_text(encoding="utf-8")
            r = parse_judgment(raw)
            if not r["paragraphs"]:
                skipped += 1
                continue

            key = f.stem
            row = meta.loc[key] if key in meta.index else None
            date = None
            if row is not None:
                d = pd.to_datetime(row["decision_date"], format="%d-%m-%Y", errors="coerce")
                date = d.date() if pd.notna(d) else None

            cur = conn.execute(
                """
                INSERT INTO cases (title, court, decision_date, bench_size, neutral_citation,
                                   source_url, pdf_path, parse_quality)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (source_url) DO UPDATE SET
                  title=EXCLUDED.title, court=EXCLUDED.court, decision_date=EXCLUDED.decision_date,
                  bench_size=EXCLUDED.bench_size, neutral_citation=EXCLUDED.neutral_citation,
                  pdf_path=EXCLUDED.pdf_path, parse_quality=EXCLUDED.parse_quality
                RETURNING id
                """,
                (
                    _s(row["title"]) if row is not None else None,
                    _s(row["court"]) if row is not None else "Supreme Court of India",
                    date,
                    bench_size(raw),
                    _s(row["case_id"]) if row is not None else None,
                    f"{BASE}/data/tar/year={year}/english/english.tar#{key}_EN.pdf",
                    f"{year}_english.tar::{key}_EN.pdf",
                    r["quality"],
                ),
            )
            case_id = cur.fetchone()[0]
            conn.execute("DELETE FROM paragraphs WHERE case_id=%s", (case_id,))
            with conn.cursor() as c2:
                c2.executemany(
                    "INSERT INTO paragraphs (case_id, para_no, section_type, text) "
                    "VALUES (%s,%s,'body',%s)",
                    [(case_id, n, t) for n, t in r["paragraphs"]],
                )
            cases += 1
            paras += len(r["paragraphs"])

    print(f"{year}: loaded {cases} cases, {paras} paragraphs, skipped {skipped}")
