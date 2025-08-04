import os

INPUT_DIR = 'text_data_before_stage_2'
CLEAN_TEXT_DIR = 'clean_text_data'
CLEAN_META_DIR = 'clean_metadata'
FILTERED_META_DIR = 'filtered_metadata'
ERROR_DIR = 'errors'

# Create output directories if they don't exist
os.makedirs(CLEAN_TEXT_DIR, exist_ok=True)
os.makedirs(CLEAN_META_DIR, exist_ok=True)
os.makedirs(FILTERED_META_DIR, exist_ok=True)
os.makedirs(ERROR_DIR, exist_ok=True)

