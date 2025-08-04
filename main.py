import os
import re
import time
from config import INPUT_DIR
from processor import process_file

def main():
    files = sorted(os.listdir(INPUT_DIR))
    total_start = time.time()

    # Group by file_id
    file_ids = set()
    for file in files:
        if file.endswith(".parquet"):
            match = re.findall(r'\d+', file)
            if match:
                file_ids.add(match[-1])

    for file_id in sorted(file_ids):
        text_file = os.path.join(INPUT_DIR, f"clean_cc_phase_1_textdata_{file_id}.parquet")
        meta_file = os.path.join(INPUT_DIR, f"clean_cc_phase_1_metadata_{file_id}.parquet")

        if os.path.exists(text_file) and os.path.exists(meta_file):
            start = time.time()
            process_file(text_file, meta_file, file_id)
            end = time.time()
            print(f"Completed file_id = {file_id} in {(end - start):.2f} seconds.\n")
        else:
            print(f"Missing files for file_id = {file_id}, skipping...")

    total_end = time.time()
    print(f"Total execution time: {(total_end - total_start) / 60:.2f} minutes.")

if __name__ == "__main__":
    main()
