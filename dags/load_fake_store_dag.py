from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
sys.path.append('/opt/airflow/etl')
from load_fake_store_etl import run_etl

default_args = {
    'owner': 'Lakshmi',
    'start_date': datetime(2025, 11, 14),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='load_fake_store',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
    tags=['snowflake', 'fakestore'],
) as dag:

    run_etl_task = PythonOperator(
        task_id='run_etl',
        python_callable=run_etl,
    )