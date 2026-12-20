import sys

from app.ingestion.loader import load_year

for y in sys.argv[1:]:
    load_year(int(y))
