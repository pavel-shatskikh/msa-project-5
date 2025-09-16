from datetime import datetime, timedelta
import os
import pandas as pd
import psycopg2

from airflow import DAG
from airflow.decorators import task
from airflow.operators.empty import EmptyOperator
from airflow.operators.email import EmailOperator
from airflow.utils.trigger_rule import TriggerRule

PG_CONN = {
    "host": os.environ.get("POSTGRES_HOST", "postgres"),
    "port": int(os.environ.get("POSTGRES_PORT", "5432")),
    "dbname": os.environ.get("POSTGRES_DB", "airflow"),
    "user": os.environ.get("POSTGRES_USER", "airflow"),
    "password": os.environ.get("POSTGRES_PASSWORD", "airflow"),
}

default_args = {
    "owner": "data-eng",
    "email": ["owner@example.com"],
    "email_on_failure": True,
    "email_on_success": False,
    "retries": 2,
    "retry_delay": timedelta(seconds=20),
}

with DAG(
    dag_id="example_dag",
    start_date=datetime(2025, 9, 1),
    schedule_interval=None, # запускаем вручную
    catchup=False,
    default_args=default_args,
    tags=["poc", "batch"],
) as dag:

    start = EmptyOperator(task_id="start")

    @task(task_id="read_csv")
    def read_csv():
        df = pd.read_csv("/opt/airflow/data/deliveries.csv")
        failed = int((df["delivery_status"] == "failed").sum())
        total = int(len(df))
        return {"failed": failed, "total": total}

    @task(task_id="read_postgres")
    def read_postgres():
        sql = "SELECT status, COUNT(*) FROM orders GROUP BY status;"
        with psycopg2.connect(**PG_CONN) as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
        return {row[0]: row[1] for row in rows}

    @task.branch(task_id="branch")
    def decide_branch(csv_stats: dict):
        failed = csv_stats["failed"]
        total = max(csv_stats["total"], 1)
        ratio = failed / total
        return "alert_path" if ratio > 0.3 else "normal_path"

    normal_path = EmptyOperator(task_id="normal_path")
    alert_path  = EmptyOperator(task_id="alert_path")

    @task(task_id="process_data", retries=1, retry_delay=timedelta(seconds=10))
    def process_data():
        # эмуляция запуска BigQuery
        return "ok"

    # fallback сработает, если упадёт process_data
    fallback = EmptyOperator(
        task_id="fallback_handler",
        trigger_rule=TriggerRule.ONE_FAILED
    )

    notify_success = EmailOperator(
        task_id="notify_success",
        to="owner@example.com",
        subject="[POC] DAG succeeded",
        html_content="POC batch pipeline completed successfully.",
        trigger_rule=TriggerRule.ALL_SUCCESS,
    )

    notify_failure = EmailOperator(
        task_id="notify_failure",
        to="owner@example.com",
        subject="[POC] DAG failed",
        html_content="POC batch pipeline failed. Check logs.",
        trigger_rule=TriggerRule.ONE_FAILED,
    )

    end = EmptyOperator(task_id="end")

    csv_stats = read_csv()
    orders = read_postgres()
    branch = decide_branch(csv_stats)

    start >> [csv_stats, orders] >> branch
    branch >> normal_path >> process_data()
    branch >> alert_path  >> process_data()

    process_data() >> end
    process_data() >> [notify_success, notify_failure, fallback]
