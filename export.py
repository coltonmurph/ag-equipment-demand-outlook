"""Export warehouse tables to data/outputs/ as CSVs for Power BI."""
from pathlib import Path
import sys
import duckdb

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "warehouse.duckdb"
OUT = ROOT / "data" / "outputs"

TABLES = ["fact_indicator_monthly", "dim_indicator", "dim_date", "model_monthly"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB), read_only=True)
    ok = True
    for table in TABLES:
        try:
            path = OUT / f"{table}.csv"
            con.execute(f"copy (select * from {table} order by all) to '{path}' (header, delimiter ',')")
            n = con.execute(f"select count(*) from {table}").fetchone()[0]
            print(f"exported {table}: {n} rows")
        except Exception as e:
            print(f"export {table} FAILED: {e}")
            ok = False
    con.close()
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()