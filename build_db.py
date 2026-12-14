import duckdb
from pathlib import Path

con = duckdb.connect("data/warehouse.duckdb")

for sql_file in sorted(Path("sql").glob("*.sql")):
    con.sql(sql_file.read_text())
    print(f"built {sql_file.name} successfully")

con.close()
