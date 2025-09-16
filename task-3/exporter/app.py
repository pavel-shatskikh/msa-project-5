import os, sys, time, csv, pathlib, psycopg2
from datetime import datetime, timezone

def env(name, default=None, required=False):
    v = os.getenv(name, default)
    if required and (v is None or v == ""):
        print(f"can't find property: {name}")
        sys.exit(42)
    return v

PGHOST = env("PGHOST", required=True)
PGPORT = int(env("PGPORT", "5432"))
PGDATABASE = env("PGDATABASE", required=True)
PGUSER = env("PGUSER", required=True)
PGPASSWORD = env("PGPASSWORD", required=True)
TABLE = env("TABLE", "shipments")
OUTPUT_DIR = pathlib.Path(env("OUTPUT_DIR", "/data"))

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
ts = datetime.now(timezone.utc).strftime("%Y%m%d")
outfile = OUTPUT_DIR / f"{TABLE}-{ts}.csv"

dsn = f"host={PGHOST} port={PGPORT} dbname={PGDATABASE} user={PGUSER} password={PGPASSWORD}"

print(f"table={TABLE} to file: {outfile}")

with psycopg2.connect(dsn) as conn:
    conn.set_session(readonly=True, autocommit=True)
    with conn.cursor() as cur, open(outfile, "w", newline="", encoding="utf-8") as f:
        cur.copy_expert(f"COPY {TABLE} TO STDOUT WITH CSV HEADER", f)

try:
    with open(outfile, "r", encoding="utf-8") as f:
        print(f.read())
except Exception as e:
    print(f"error while printing file: {e}")

size = outfile.stat().st_size if outfile.exists() else 0
print(f"file={outfile}, size={size}")
