import duckdb

con = duckdb.connect("data/warehouse.duckdb")

for table in ["stg_fred", "stg_nass", "stg_purdue", "stg_ers"]:
    print(f"--- {table} ---")
    con.sql(f"""
        SELECT series_id,
               COUNT(*)                AS rows,
               MIN(date)               AS start_date,
               MAX(date)               AS end_date,
               COUNT(*) - COUNT(value) AS missing_values,
               COUNT(*) - COUNT(date)  AS missing_dates
        FROM {table}
        GROUP BY series_id
        ORDER BY series_id
    """).show(max_width=250)

con.close()