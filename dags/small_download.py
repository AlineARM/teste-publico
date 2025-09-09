from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "tasks"))

from clean_up import clean_up
from download_zip import download_zip
from unzip import unzip
from split import split
from upload import upload
from enqueue import enqueue

with DAG(
        dag_id="download_unpack_upload_test_file",
        start_date=datetime(2025, 9, 8),
        schedule_interval=None,
        catchup=False,
        tags=["test"]
) as dag:
    task_clean = PythonOperator(
        task_id="clean_up",
        python_callable=clean_up
    )

    task_download = PythonOperator(
        task_id="download_zip",
        python_callable=download_zip
    )

    task_unzip = PythonOperator(
        task_id="unzip",
        python_callable=unzip
    )

    task_split = PythonOperator(
        task_id="split",
        python_callable=split
    )


    task_upload_minio = PythonOperator(
        task_id="upload_to_minio",
        python_callable=upload
    )


    task_enqueue = PythonOperator(
        task_id="enqueue",
        python_callable=enqueue
    )

    task_clean >> task_download >> task_unzip >> task_split >> task_upload_minio >> task_enqueue
