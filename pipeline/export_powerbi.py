"""PASS -> exporte les tables Gold en CSV pour Power BI (dossier exports/)."""
import duckdb
from config import DB_PATH, ROOT

out = ROOT / "exports"; out.mkdir(exist_ok=True)
con = duckdb.connect(str(DB_PATH), read_only=True)
for t in ["fct_orders", "dim_customers", "agg_sales_monthly"]:
    con.execute(f"COPY {t} TO '{(out / (t + '.csv')).as_posix()}' (HEADER, DELIMITER ',')")
    print(f"[Power BI] exports/{t}.csv")
con.close()
