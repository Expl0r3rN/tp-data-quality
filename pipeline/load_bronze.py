"""Etape 1 - Charge le CSV brut dans DuckDB (couche Bronze), sans transformation."""
import duckdb
from config import DB_PATH, RAW_CSV

con = duckdb.connect(str(DB_PATH))
con.execute(f"""
    CREATE OR REPLACE TABLE bronze_orders AS
    SELECT *, current_timestamp AS loaded_at
    FROM read_csv_auto('{RAW_CSV.as_posix()}', all_varchar=true)
""")
n = con.execute("SELECT COUNT(*) FROM bronze_orders").fetchone()[0]
con.close()
print(f"[Bronze] {n} lignes chargees dans bronze_orders")
