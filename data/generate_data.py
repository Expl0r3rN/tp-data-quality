"""Generates a raw e-commerce orders CSV (Bronze source).
Usage:  python data/generate_data.py            -> clean data
        python data/generate_data.py --corrupt  -> injects anomalies (to demo FAIL)"""
import csv, random, sys
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
corrupt = "--corrupt" in sys.argv
out = Path(__file__).parent / "raw_orders.csv"

cities = ["Tetouan", "Tanger", "Rabat", "Casablanca", "Fes", "Marrakech", "Agadir"]
products = [("Laptop", "Electronique", 7500), ("Souris", "Electronique", 120),
            ("Clavier", "Electronique", 250), ("Chaise", "Mobilier", 900),
            ("Bureau", "Mobilier", 1800), ("Cahier", "Papeterie", 15),
            ("Stylo", "Papeterie", 5), ("Ecran", "Electronique", 1600)]
statuses = ["livree", "en_cours", "annulee"]
now = datetime.now()

rows = []
for i in range(1, 1001):
    p, cat, price = random.choice(products)
    cid = random.randint(1, 200)
    rows.append({
        "order_id": i,
        "customer_id": cid,
        "customer_email": f"client{cid}@mail.com",
        "city": random.choice(cities),
        "product": p, "category": cat,
        "quantity": random.randint(1, 5),
        "unit_price": price,
        "status": random.choices(statuses, [0.75, 0.15, 0.10])[0],
        "order_date": (now - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d"),
    })

if corrupt:
    rows[10]["customer_id"] = ""            # completude
    rows[20]["customer_email"] = "pas_un_email"  # validite
    rows[30]["quantity"] = -3               # validite
    rows[40]["status"] = "inconnu"          # valeur non acceptee
    rows.append(dict(rows[5]))              # doublon order_id (unicite)

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)
print(f"{len(rows)} lignes ecrites dans {out} (corrupt={corrupt})")
