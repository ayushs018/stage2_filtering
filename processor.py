import pandas as pd
from tqdm import tqdm
from multiprocessing import Pool, cpu_count
from functools import partial
from config import CLEAN_TEXT_DIR, CLEAN_META_DIR, FILTERED_META_DIR, ERROR_DIR
from pipeline import apply_all_filters, passed_all


def process_row(row, file_id):
    try:
        text = str(row["text"])
        uid = row["uid"]
        lang = row["lang"]

        filters = apply_all_filters(text, lang)
        record = {"uid": uid, "lang": lang, **filters, "file_id": file_id}

        if passed_all(filters):
            return "clean", {"uid": uid, "text": text}, record
        else:
            return "filtered", None, record

    except Exception as e:
        return "error", {"uid": row.get("uid", "N/A"), "error_message": str(e)}, None


def process_file(textdata_path, metadata_path, file_id):
    try:
        text_df = pd.read_parquet(textdata_path, columns=["uid", "text"])
        meta_df = pd.read_parquet(metadata_path, columns=["uid", "lang"])
        df = pd.merge(meta_df, text_df, on="uid", how="inner")
    except Exception as e:
        print(f"[ERROR] Failed to load or merge input files for file_id={file_id}: {e}")
        return

    clean_rows, clean_meta, filtered_meta, errors = [], [], [], []
    num_workers = min(cpu_count(), 32)
    with Pool(processes=num_workers) as pool:
        partial_func = partial(process_row, file_id=file_id)
        results = list(tqdm(pool.imap(partial_func, [row for _, row in df.iterrows()]), total=len(df), desc=f"Processing File {file_id}"))

    for result_type, text_row, meta_row in results:
        if result_type == "clean":
            clean_rows.append(text_row)
            clean_meta.append(meta_row)
        elif result_type == "filtered":
            filtered_meta.append(meta_row)
        elif result_type == "error":
            errors.append(text_row)


    pd.DataFrame(clean_rows).to_parquet(f"{CLEAN_TEXT_DIR}/clean_stage_2_text_data_{file_id}.parquet", index=False)
    pd.DataFrame(clean_meta).to_parquet(f"{CLEAN_META_DIR}/clean_stage_2_metadata_{file_id}.parquet", index=False)
    pd.DataFrame(filtered_meta).to_parquet(f"{FILTERED_META_DIR}/filtered_stage_2_metadata_{file_id}.parquet", index=False)
    pd.DataFrame(errors).to_parquet(f"{ERROR_DIR}/errors_stage_2_{file_id}.parquet", index=False)

