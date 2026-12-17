import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()
url = os.environ["DATABASE_URL"].replace("postgresql+psycopg://", "postgresql://")
sql = Path("app/db/init.sql").read_text()

with psycopg.connect(url) as conn:
    conn.execute(sql)
    rows = conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY 1"
    ).fetchall()
    print("tables:", [r[0] for r in rows])
