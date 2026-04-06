import json
from pathlib import Path
from config import PROCESSED_DIR, CHUNKS_PATH, CHUNK_SIZE, CHUNK_OVERLAP

# Chunks a single text string
def chunk_text(text: str, company_name: str) -> list:
    words = text.split()
    step = CHUNK_SIZE - CHUNK_OVERLAP
    chunks_list = []

    for chunk_id, i in enumerate(range(0, len(words), step)):
        chunk_word = words[i:i + CHUNK_SIZE]
        chunk_text = " ".join(chunk_word)
        chunk_dic = {
            "company": company_name,
            "chunk_id": chunk_id,
            "text": chunk_text
        }
        chunks_list.append(chunk_dic)

    return chunks_list

# Processes a single .txt file reads from PROCESSED_DIR, calls the chunking function, returns the list of chunks.
def process_file(file_path: Path) -> list:
    content = file_path.read_text(encoding="utf-8")
    company_name = file_path.stem.split("_")[0]
    chunks = chunk_text(content, company_name)

    return chunks

# Processes all files
def process_all_files() -> None:
    all_chunks = []

    for file in PROCESSED_DIR.glob("*.txt"):
        file_chunks = process_file(file)
        all_chunks.extend(file_chunks)

    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f"Total chunks saved: {len(all_chunks)}")
