import sys
sys.path.insert(0, '/data/huggingface/projects/finrag')

from processing.chunker import process_all_files
process_all_files()