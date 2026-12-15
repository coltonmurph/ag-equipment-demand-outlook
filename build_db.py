import sys
import duckdb
from pathlib import Path

con = duckdb.connect("data/warehouse.duckdb")

# build tables
for sql_file in sorted(Path("sql").glob("*.sql")):
    con.sql(sql_file.read_text())
    print(f"built {sql_file.name} successfully")

# run tests
failed = []
for test_file in sorted(Path("tests").glob("*.sql")):
    rows = con.sql(test_file.read_text()).fetchall()
    if len(rows) > 0:
        print(f"FAILED {test_file.name}: {len(rows)} problem rows, e.g. {rows[:3]}")
        failed.append(test_file.name)
    else:
        print(f"passed {test_file.name}")

con.close()

if failed:
    sys.exit(1)   # non-zero exit = GitHub Actions marks the run as failed
print("all tests passed")
