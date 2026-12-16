"""Simule un bug APRES la transformation : injecte des anomalies dans la table Gold,
pour montrer que Soda les detecte (branche FAIL -> alerte)."""
import duckdb
from config import DB_PATH

con = duckdb.connect(str(DB_PATH))
con.execute("""INSERT INTO fct_orders
  SELECT order_id, NULL, 'email_invalide', city, product, category, -1, unit_price,
         -unit_price, 'inconnu', order_date, updated_at - INTERVAL 3 DAY
  FROM fct_orders LIMIT 3""")
con.execute("UPDATE fct_orders SET updated_at = updated_at - INTERVAL 3 DAY")
con.close()
print("[Simulation] 3 lignes corrompues + donnees vieillies de 3 jours injectees dans fct_orders")
