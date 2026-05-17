import logging
import pandas as pd
from pathlib import Path
import hashlib

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
    
path_name = Path(__file__).parent.parent / 'data'
columns_to_normalize_datime = ['order_date']
datetime_format = '%m/%d/%y %H:%M'
column_to_drop_embedded_headers = 'order_id'
header_embedded_to_drop = 'Order ID'
columns_to_drop = []

def merge_csv_files(path:str) -> pd.DataFrame:
    logging.info('Starting CSV files merge...')

    origin_folder_path = Path(path)
    if not origin_folder_path.exists():
        raise FileNotFoundError(f'Folder not found: {origin_folder_path}')
    
    df_list = []

    for file in origin_folder_path.glob('*.csv'):
        try:
            df = pd.read_csv(file)
            df_list.append(df)

        except Exception as e:
            logging.error(f'Error reading file {file.name}: {e}')
            raise

    final_df = pd.concat(df_list, ignore_index=True)

    logging.info(f'Merged files: {len(df_list)}')
    logging.info(f'Final dataframe shape: {final_df.shape}')

    return final_df

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    logging.info('Starting the normalization of column names...')
    df.columns = (
        df.columns
        .str.lower()
        .str.replace(' ', '_')
        .str.strip()
    )
    logging.info(f'{len(df.columns)} colunas normalizadas')
    return df

def normalize_datetime_columns(df: pd.DataFrame, columns_names: list[str], datetime_format: str) -> pd.DataFrame:
    logging.info('Starting the normalization of datetime columns...')

    for name in columns_names:
        if name not in df.columns:
            raise KeyError(f'Column not found: {name}')
        
        df[name] = pd.to_datetime(
            df[name],
            format= datetime_format,
            errors='coerce'
        )

    logging.info(f'Datetime columns normalized: {columns_names}')

    return df

def drop_duplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
    logging.info('Removing duplicate rows...')

    duplicates = df.duplicated().sum()
    logging.info(f'{duplicates} duplicated rows found')

    df = df.drop_duplicates().reset_index(drop=True)

    logging.info('Duplicated rows removed')
    return df

def remove_embedded_headers(df: pd.DataFrame, column_name: str, header_value: str) -> pd.DataFrame:
    logging.info('Removing embedded headers...')

    if column_name not in df.columns:
        raise KeyError(f'Column not found: {column_name}')
    
    removed_rows = (
        df[column_name] == header_value
    ).sum()

    df = df[
        df[column_name] != header_value
    ].reset_index(drop=True)
         
    logging.info(f'{removed_rows} embedded header rows removed')

    return df

def remove_empty_rows(df: pd.DataFrame) -> pd.DataFrame:
    logging.info('Removing empty rows...')

    empty_rows = df.isna().all(axis=1).sum()

    df = df.dropna(how='all').reset_index(drop=True)

    logging.info(f'{empty_rows} empty rows removed')

    return df

def drop_columns(df: pd.DataFrame, column_names: list[str]) -> pd.DataFrame:
    logging.info('Removing columns...')

    if not column_names:
        logging.info('No columns to drop')

        return df
    
    df = df.drop(columns=column_names)

    logging.info(f'Columns removed: {column_names}')

    return df

def data_transformations():
    df = merge_csv_files(path_name)
    df = normalize_columns(df)
    df = normalize_datetime_columns(df, columns_to_normalize_datime, datetime_format)
    df = drop_duplicate_rows(df)
    df = remove_embedded_headers(df, column_to_drop_embedded_headers, header_embedded_to_drop)
    df = remove_empty_rows(df)
    df = drop_columns(df, columns_to_drop)

    return df