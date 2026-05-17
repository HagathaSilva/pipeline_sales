from datetime import datetime, timedelta
from airflow.decorators import dag, task
from pathlib import Path
import sys, os

sys.path.insert(0, '/opt/airflow/src')

from extract_data import extract_data_files
from transform_data import data_transformations
from load_data import load_data_to_database
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)

ORIGIN_FOLDER_PATH = os.getenv('ORIGIN_FOLDER_PATH')

@dag(
    dag_id='pipeline_vendas',
    default_args={
        'owner': 'airflow',
        'depends_on_past': False,
        'retries': 2,
        'retry_delay': timedelta(minutes=5)
    },
    description='Pipeline ETL - Sales',
    schedule='0 */1 * * *',
    start_date=datetime(2026, 5, 16),
    catchup=False,
    tags=['sales', 'etl']
)

def pipeline_sales():
    @task
    def extract():
        extract_data_files(ORIGIN_FOLDER_PATH)
    
    @task
    def transform():
        df = data_transformations()
        df.to_parquet('/opt/airflow/data/temp_data.parquet', index=False)

    @task
    def load():
        import pandas as pd
        df = pd.read_parquet('/opt/airflow/data/temp_data.parquet')
        load_data_to_database('tb_sales', df)

    extract() >> transform() >> load()

pipeline_sales()