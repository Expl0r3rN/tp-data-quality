# TP – Pipeline de données avec contrôle qualité

```
Données brutes (Bronze) → Great Expectations → dbt → dbt tests → Données exploitables (Gold)
   → Soda (Volume, Fraîcheur, Complétude, Unicité, Validité, Schéma)
        ├── PASS → export Power BI / Reporting
        └── FAIL → Alerte au Data Engineer
Planification automatique : GitHub Actions (+ DAG Airflow fourni)
```

**Base de données :** DuckDB (un seul fichier `warehouse.duckdb`, rien à installer).
**Jeu de données :** 1000 commandes e-commerce générées (`data/generate_data.py`).

## Structure

| Dossier / fichier | Rôle |
|---|---|
| `data/generate_data.py` | Génère `raw_orders.csv` (option `--corrupt` pour injecter des erreurs) |
| `pipeline/load_bronze.py` | Charge le CSV brut → table `bronze_orders` |
| `pipeline/validate_bronze_gx.py` | **Great Expectations** : 8 expectations sur les données entrantes |
| `dbt_project/models/staging/` | **dbt** : nettoyage + typage (`stg_orders`) |
| `dbt_project/models/gold/` | **Gold** : `fct_orders`, `dim_customers`, `agg_sales_monthly` |
| `dbt_project/models/schema.yml` | **dbt tests** : unique, not_null, accepted_values, relationships |
| `soda/checks.yml` | **Soda** : les 6 contrôles (volume, fraîcheur, complétude, unicité, validité, schéma) |
| `pipeline/alert.py` | **FAIL** → alerte (fichier + Discord/Slack + email optionnels) |
| `pipeline/export_powerbi.py` | **PASS** → exporte les tables Gold en CSV pour Power BI |
| `pipeline/run_pipeline.py` | Orchestre toutes les étapes |
| `.github/workflows/data_pipeline.yml` | **GitHub Actions** : exécution quotidienne automatique |
| `airflow/dags/data_quality_dag.py` | Version **Airflow** du même pipeline |

## Installation (Windows / PowerShell)

Prérequis : **Python 3.11** (python.org). Éviter 3.13, certaines librairies ne s'installent pas.

```powershell
cd tp-data-quality
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> Si `Activate.ps1` est bloqué : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` puis réessayer.

## Exécution

```powershell
# 1) Cas normal -> tout PASS -> exports/ prêts pour Power BI
python data/generate_data.py
python pipeline/run_pipeline.py

# 2) Démo FAIL Soda : anomalies injectées dans Gold -> alerte dans alerts/
python pipeline/run_pipeline.py --simulate-fail

# 3) Démo FAIL Great Expectations : données brutes corrompues -> pipeline stoppé + alerte
python data/generate_data.py --corrupt
python pipeline/run_pipeline.py
python data/generate_data.py          # remettre des données propres
```

Commandes individuelles (si le prof veut voir chaque outil séparément) :

```powershell
$env:DUCKDB_PATH = "$PWD\warehouse.duckdb"
python pipeline/load_bronze.py
python pipeline/validate_bronze_gx.py
dbt run  --project-dir dbt_project --profiles-dir dbt_project
dbt test --project-dir dbt_project --profiles-dir dbt_project
soda scan -d warehouse -c soda/configuration.yml soda/checks.yml
```

## Power BI

1. Lancer le pipeline (cas normal) → les fichiers sont dans `exports/`.
2. Power BI Desktop → **Obtenir les données → Texte/CSV** → charger `fct_orders.csv`, `dim_customers.csv`, `agg_sales_monthly.csv`.
3. Relation : `fct_orders[customer_id]` → `dim_customers[customer_id]`.
4. Visuels suggérés : chiffre d'affaires par mois (courbe), CA par ville (barres), CA par catégorie (anneau), top 10 clients (tableau), cartes KPI (nb commandes, CA total).

## GitHub Actions

1. Créer un repo GitHub et pousser le projet :
   ```powershell
   git init; git add .; git commit -m "TP data quality pipeline"
   git branch -M main
   git remote add origin https://github.com/<votre-user>/tp-data-quality.git
   git push -u origin main
   ```
2. Onglet **Actions** : le workflow tourne à chaque push et tous les jours à 06:00 UTC.
3. Démo FAIL : **Actions → Data Quality Pipeline → Run workflow → cocher "simulate_fail"**.
   Le job échoue (rouge), GitHub envoie un email d'échec, et l'alerte est téléchargeable dans les artifacts.
4. (Optionnel) Alerte Discord : créer un webhook Discord → **Settings → Secrets → Actions → `ALERT_WEBHOOK_URL`**.

## Airflow (optionnel)

Airflow ne tourne pas nativement sous Windows (utiliser Docker ou WSL). Copier le projet dans le conteneur, mettre `airflow/dags/data_quality_dag.py` dans le dossier `dags/`, définir `PROJECT_DIR`. Le DAG enchaîne les mêmes 6 tâches et appelle l'alerte en cas d'échec.
