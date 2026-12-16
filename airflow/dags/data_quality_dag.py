"""DAG Airflow equivalent au workflow GitHub Actions.
Copier le projet dans le conteneur Airflow et definir PROJECT_DIR."""
import os
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT_DIR = os.getenv("PROJECT_DIR", "/opt/airflow/tp-data-quality")
ENV = {"DUCKDB_PATH": f"{PROJECT_DIR}/warehouse.duckdb", "PATH": os.environ.get("PATH", "")}
DBT = f"dbt --project-dir {PROJECT_DIR}/dbt_project --profiles-dir {PROJECT_DIR}/dbt_project"

def alert_on_failure(context):
    import sys; sys.path.insert(0, f"{PROJECT_DIR}/pipeline")
    from alert import send_alert
    send_alert(context["task_instance"].task_id, str(context.get("exception")))

with DAG(
    dag_id="data_quality_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule="0 6 * * *",
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=5),
                  "on_failure_callback": alert_on_failure},
    tags=["data-quality", "dbt", "soda", "great-expectations"],
) as dag:
    def bash(task_id, cmd):
        return BashOperator(task_id=task_id, bash_command=f"cd {PROJECT_DIR} && {cmd}", env=ENV)

    load = bash("load_bronze", "python pipeline/load_bronze.py")
    gx = bash("great_expectations", "python pipeline/validate_bronze_gx.py")
    dbt_run = bash("dbt_run", f"{DBT} run")
    dbt_test = bash("dbt_test", f"{DBT} test")
    soda = bash("soda_scan", "soda scan -d warehouse -c soda/configuration.yml soda/checks.yml")
    export = bash("export_powerbi", "python pipeline/export_powerbi.py")

    load >> gx >> dbt_run >> dbt_test >> soda >> export
