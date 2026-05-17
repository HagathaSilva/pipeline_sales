from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)

user = os.getenv('DB_USER')
password = os.getenv('DB_PASSWORD')
database = os.getenv('DB_NAME')
host = os.getenv('DB_HOST')
port = os.getenv('DB_PORT')

def create_database_connection():
    logging.info(f'Conectado em {host}:{port}/{database}')
    return create_engine(
        f"postgresql+psycopg2://{user}:{quote_plus(password)}@{host}:{port}/{database}"
    )

connection = create_database_connection()

def load_data_to_database(table_name: str, df):
    df.to_sql(
        name=table_name,
        con=connection,
        if_exists='append',
        index=False
    )

    logging.info('Dados carregados com sucesso!\n')

    df_check = pd.read_sql(f'SELECT * FROM {table_name}', con=connection)
    logging.info(f'Total de registro na tabela: {len(df_check)}\n')