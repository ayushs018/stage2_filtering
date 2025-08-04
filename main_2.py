import os
import re
from config import INPUT_DIR
from processor import process_file
import time 

def main():
    files = sorted(os.listdir(INPUT_DIR))
    total_start = time.time() 
    for file in files:
        if file.endswith(".parquet"):
            start = time.time()
            file_id = re.findall(r'\d+', file)[-1]
            process_file(os.path.join(INPUT_DIR, file), file_id)
            end = time.time()
            print(f"Completed file_id = {file_id} in {(end - start):.2f} seconds.\n")

    total_end = time.time()
    print(f"Total execution time: {(total_end - total_start) / 60:.2f} minutes.")

if __name__ == "__main__":
    main()



import os
import re
import time
import pandas as pd

from config import INPUT_DIR
from processor import process_entry

def main():
    total_start = time.time()

    # Identify the relevant text and metadata files
    text_file = None
    metadata_file = None

    for f in sorted(os.listdir(INPUT_DIR)):
        if "textdata" in f and f.endswith(".parquet"):
            text_file = os.path.join(INPUT_DIR, f)
        elif "metadata" in f and f.endswith(".parquet"):
            metadata_file = os.path.join(INPUT_DIR, f)

    if not text_file or not metadata_file:
        print("Required text or metadata parquet files not found.")
        return

    # Read metadata and text data
    print("Loading metadata and text data...")
    metadata_df = pd.read_parquet(metadata_file)
    text_df = pd.read_parquet(text_file)

    # Merge text and metadata by 'uid'
    merged_df = pd.merge(text_df, metadata_df, on='uid', how='inner')
    print(f"Loaded {len(merged_df)} records for processing.\n")

    for idx, row in merged_df.iterrows():
        uid = row['uid']
        lang = row['lang']
        text = row['text']
        process_entry(uid, text, lang)  # Your per-entry filtering logic
        if idx % 1000 == 0 and idx != 0:
            print(f"Processed {idx} entries...")

    total_end = time.time()
    print(f"\nTotal execution time: {(total_end - total_start) / 60:.2f} minutes.")

if __name__ == "__main__":
    main()
