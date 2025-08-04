import pandas as pd
from tqdm import tqdm
from config import CLEAN_TEXT_DIR, CLEAN_META_DIR, FILTERED_META_DIR, ERROR_DIR
from pipeline import apply_all_filters, passed_all

def process_file(filepath, file_id):
    df = pd.read_parquet(filepath)
    column_mapping = {
        'ID': 'id',
        'DATA': 'text'
    }
    df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
    clean_rows, clean_meta, filtered_meta, errors = [], [], [], []

    for idx, row in tqdm(df.iterrows(), total=len(df), desc=f"Processing File {file_id}"):
        try:
            text = str(row['text'])
            id_ = row['id']
            url = row.get('url', '')

            filters = apply_all_filters(text)
            record = {'id': id_, 'url': url, **filters, 'file_id': file_id}

            if passed_all(filters):
                clean_rows.append({'id': id_, 'text': text})
                clean_meta.append(record)
            else:
                filtered_meta.append(record)

        except Exception as e:
            errors.append({'id': row['id'], 'error_message': str(e)})

    pd.DataFrame(clean_rows).to_parquet(f"{CLEAN_TEXT_DIR}/clean_stage_2_text_data_{file_id}.parquet", index=False)
    pd.DataFrame(clean_meta).to_parquet(f"{CLEAN_META_DIR}/clean_stage_2_metadata_{file_id}.parquet", index=False)
    pd.DataFrame(filtered_meta).to_parquet(f"{FILTERED_META_DIR}/filtered_stage_2_metadata_{file_id}.parquet", index=False)
    pd.DataFrame(errors).to_parquet(f"{ERROR_DIR}/errors_stage_II_{file_id}.parquet", index=False)
