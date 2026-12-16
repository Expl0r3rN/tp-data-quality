"""Orchestrateur du pipeline complet :
Bronze -> Great Expectations -> dbt run -> dbt test -> (Gold) -> Soda -> PASS (export Power BI) / FAIL (alerte)

  python pipeline/run_pipeline.py                 # pipeline normal
  python pipeline/run_pipeline.py --soda-only     # controles Soda seuls (planification reguliere)
  python pipeline/run_pipeline.py --simulate-fail # injecte des anomalies dans Gold avant Soda
"""
import os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from config import ROOT, DB_PATH
from alert import send_alert

PY = sys.executable
BIN = Path(PY).parent
os.environ["DUCKDB_PATH"] = str(DB_PATH)
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
os.environ["TQDM_DISABLE"] = "1"  # cache les barres de progression GX

def tool(name):  # dbt / soda installes dans le meme venv
    for c in [BIN / name, BIN / f"{name}.exe"]:
        if c.exists(): return str(c)
    return name

DBT = [tool("dbt"), "--no-use-colors"]
DBT_ARGS = ["--project-dir", str(ROOT / "dbt_project"), "--profiles-dir", str(ROOT / "dbt_project")]

def step(title, cmd):
    print(f"\n{'=' * 70}\n>>> {title}\n{'=' * 70}", flush=True)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = p.stdout + p.stderr
    print(out)
    if p.returncode != 0:
        print(f"--> FAIL : {title}")
        send_alert(title, out)
        sys.exit(1)
    print(f"--> OK : {title}")

args = sys.argv[1:]
if "--soda-only" not in args:
    step("1. Chargement Bronze", [PY, "pipeline/load_bronze.py"])
    step("2. Great Expectations - validation des donnees entrantes", [PY, "pipeline/validate_bronze_gx.py"])
    step("3. dbt run - transformation (Bronze -> Gold)", DBT + ["run"] + DBT_ARGS)
    step("4. dbt test - validation des modeles", DBT + ["test"] + DBT_ARGS)
if "--simulate-fail" in args:
    step("Simulation d'anomalies dans Gold", [PY, "pipeline/simulate_gold_anomaly.py"])
step("5. Soda - Data Quality Monitoring",
     [tool("soda"), "scan", "-d", "warehouse", "-c", "soda/configuration.yml", "soda/checks.yml"])
step("6. PASS - export Gold pour Power BI", [PY, "pipeline/export_powerbi.py"])
print("\nPIPELINE TERMINE : donnees conformes, pretes pour Power BI")
