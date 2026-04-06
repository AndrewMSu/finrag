from pathlib import Path

# Takes current file path and converts to full path so /data/huggingface/projects/finrag
BASE_DIR = Path(__file__).resolve().parent

# Data directories like /data/huggingface/projects/finrag/data/raw based on BASE_DIR
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

# FAISS index is a binary file that stores the vectors
INDEX_DIR = BASE_DIR / "rag" / "index"
INDEX_PATH = INDEX_DIR / "faiss.index"
CHUNKS_PATH = INDEX_DIR / "chunks.json"

# Create directories if they do not exist yet
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)

# Company CIKs numbers
COMPANY_CIKS = {
    "Apple": "0000320193",
    "Microsoft": "0000789019",
    "Google": "0001652044",
    "Amazon": "0001018724",
    "Meta": "0001326801"
}

SEC_BASE_URL = "https://data.sec.gov"
SEC_SUBMISSIONS_URL = f"{SEC_BASE_URL}/submissions/CIK{{cik}}.json"
SEC_FACTS_URL = f"{SEC_BASE_URL}/api/xbrl/companyfacts/CIK{{cik}}.json"

# Required by SEC they will block requests without this
SEC_HEADERS = {
    "User-Agent": "Andrew Su andrew.m.su02@gmail.com",
    "Accept-Encoding": "gzip, deflate"
}

# Chunking settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# SentenceTransformer model for embeddings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# RAG settings
TOP_K = 5

#vLLM server connection
VLLM_BASE_URL = "http://localhost:8000/v1"
VLLM_API_KEY = "none"
VLLM_MODEL = "mistralai/Mistral-7B-Instruct-v0.3"

#vLLM generation parameters
VLLM_MAX_TOKENS  = 1024   # maximum tokens the model can generate per response
VLLM_TEMPERATURE = 0.1    # how deterministic vs creative the output is (0.0 - 1.0)
VLLM_TOP_P       = 0.95   # nucleus sampling threshold. Tells the model to only conside the most probable tokens
