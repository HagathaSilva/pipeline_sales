import logging
from pathlib import Path
import shutil

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def extract_data_files(path:str) -> dict[str, int | list[str]]:
    logging.info(f'Starting data extraction...')

    origin_folder_path = Path(path)

    ignored_files = []
    copied_files_counter = 0

    raw_folder_path = Path('data')
    raw_folder_path.mkdir(parents=True, exist_ok=True)

    if not origin_folder_path.exists():
        raise FileNotFoundError(f'Origin folder not found: {origin_folder_path}')
    
    for file in origin_folder_path.iterdir():
        if file.suffix == '.csv':
            file_path = Path(raw_folder_path / file.name)

            if not file_path.exists():
                shutil.copy2(file, raw_folder_path)

                logging.info(f'New file copied: {file.name}')

                copied_files_counter += 1
            else:
                ignored_files.append(file.name)

    return {
        'copied_files': copied_files_counter,
        'ignored_files': ignored_files
    }
