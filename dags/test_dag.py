from airflow import DAG
from airflow.operators.dummy import DummyOperator
from datetime import datetime

with DAG(
    dag_id='test_dag',
    start_date=datetime(2025, 11, 14),
    schedule_interval='@daily',
    catchup=False,
) as dag:
    start = DummyOperator(task_id='start')