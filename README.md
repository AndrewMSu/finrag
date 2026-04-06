# FinRAG — Financial Intelligence Engine

A production-style financial AI system that ingests real SEC EDGAR filings, retrieves relevant context using RAG, and generates structured financial insights via a locally-served LLM (Mistral-7B on vLLM).

> "I built a production-style financial AI system using SEC EDGAR data, RAG, and a vLLM-powered LLM backend to generate structured financial insights at scale."

---

## Architecture

```
User Query → FastAPI → RAG (FAISS) → vLLM (Mistral-7B) → Structured JSON
                          ↑
               SEC EDGAR → Cleaner → Chunker → Embedder
```

---

## Tech Stack

| Component | Technology | Why |
|---|---|---|
| LLM Serving | vLLM + Mistral-7B-Instruct-v0.3 | Production-grade inference, OpenAI-compatible API |
| Backend | FastAPI + Uvicorn | Async, fast, auto-generated docs |
| Vector DB | FAISS (GPU) | Sub-millisecond similarity search |
| Embeddings | SentenceTransformers (all-MiniLM-L6-v2) | Lightweight, accurate semantic embeddings |
| Data Source | SEC EDGAR API | Real, free, no API key required |
| Validation | Pydantic | Enforces structured output schema |

---

## Project Structure

```
finrag/
├── ingestion/
│   ├── sec_fetcher.py       # Fetches 10-K filings from SEC EDGAR
│   └── cleaner.py           # Strips HTML, extracts clean text
├── processing/
│   ├── chunker.py           # Splits text into overlapping chunks
│   └── embedder.py          # TODO: standalone embedding utility
├── rag/
│   ├── vector_store.py      # Builds and loads FAISS index
│   └── retriever.py         # Top-k semantic search
├── api/
│   ├── main.py              # FastAPI app and /query endpoint
│   └── schemas.py           # Pydantic output schema
├── evaluation/
│   ├── retrieval_eval.py    # RAG vs no-RAG evaluation
│   └── output_eval.py       # TODO: output quality evaluation
├── data/
│   ├── raw/                 # Raw HTML filings from SEC
│   └── processed/           # Cleaned text files
├── rag/index/
│   ├── faiss.index          # FAISS vector index
│   └── chunks.json          # Chunk text and metadata
├── tests/                   # Unit tests per module
├── config.py                # All settings in one place
└── requirements.txt
```

---

## Setup

### Prerequisites

- Ubuntu 22.04+
- Python 3.13+
- NVIDIA GPU with CUDA 12.8+ (tested on RTX 5090 24GB)
- NVIDIA drivers installed

### Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/finrag.git
cd finrag

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Configuration

Edit `config.py` to set your details:

```python
# Add your name and email for SEC EDGAR User-Agent (required)
SEC_HEADERS = {
    "User-Agent": "Your Name your@email.com",
    "Accept-Encoding": "gzip, deflate",
}

# Add or change companies (CIK numbers from SEC EDGAR)
COMPANY_CIKS = {
    "Apple":     "0000320193",
    "Microsoft": "0000789019",
    "Google":    "0001652044",
    "Amazon":    "0001018724",
    "Meta":      "0001326801"
}
```

---

## Running the System

### Step 1 — Build the data pipeline

```bash
# Fetch 10-K filings from SEC EDGAR
python -c "from ingestion.sec_fetcher import fetch_all_10ks; fetch_all_10ks()"

# Clean HTML filings
python -c "from ingestion.cleaner import process_all_files; process_all_files()"

# Chunk and embed
python -c "from processing.chunker import process_all_files; process_all_files()"

# Build FAISS index
python -c "from rag.vector_store import build_index; build_index()"
```

### Step 2 — Start the vLLM server (Terminal 1)

```bash
source venv/bin/activate
export HF_HOME=/data/huggingface/model_cache
python -m vllm.entrypoints.openai.api_server \
  --model mistralai/Mistral-7B-Instruct-v0.3 \
  --gpu-memory-utilization 0.85 \
  --port 8000
```

### Step 3 — Start the FastAPI server (Terminal 2)

```bash
source venv/bin/activate
uvicorn api.main:app --reload --port 8080
```

### Step 4 — Query the API

```bash
curl "http://localhost:8080/query?q=what+are+Apple+risks"
```

---

## API

### `GET /query`

| Parameter | Type | Description |
|---|---|---|
| `q` | string | Financial question to analyze |

### Response Schema

```json
{
    "company": "Apple Inc.",
    "summary": "Apple faces risks including supply chain disruptions...",
    "sentiment": "negative",
    "risks": [
        "Supply chain disruptions",
        "Cybersecurity threats",
        "Regulatory compliance"
    ]
}
```

### Interactive Docs

Visit `http://localhost:8080/docs` for auto-generated Swagger UI.

---

## Sample Output

**Query:** `what are Apple's main risks?`

```json
{
    "company": "Apple Inc.",
    "summary": "Apple Inc. faces various risks including industrial accidents, public health issues, business interruptions, competitive markets, technological change, R&D investments, intellectual property rights, regulatory requirements, geopolitical tensions, trade disputes, cybersecurity threats, investment risks, legal and regulatory compliance risks, and macroeconomic risks.",
    "sentiment": "negative",
    "risks": [
        "Industrial accidents at suppliers and contract manufacturers",
        "Public health issues such as pandemics",
        "Business interruptions affecting critical component suppliers",
        "Highly competitive global markets with aggressive price competition",
        "Continual improvement in product performance requirements",
        "Significant investments in R&D with potential for low returns",
        "Enforcing intellectual property rights",
        "Geopolitical tensions, trade disputes, and natural disasters",
        "Cybersecurity threats and data breaches",
        "Legal and regulatory compliance risks",
        "Macroeconomic risks including adverse global or regional economic conditions"
    ]
}
```

---

## Evaluation Results

RAG vs No-RAG comparison across 5 companies and topic-specific queries:

| Query | RAG Score | No-RAG Score |
|---|---|---|
| Apple main risks | 1.00 | 1.00 |
| Microsoft cloud revenue | 1.00 | 0.00 |
| Google advertising risks | 0.20 | 0.00 |
| Amazon AWS strategy | 1.00 | 1.00 |
| Meta privacy risks | 0.20 | 1.00 |
| **Overall** | **0.68** | **0.60** |

**Key finding:** RAG provides the most value for company-specific financial details (e.g. Microsoft cloud revenue) that the model wouldn't know from pre-training alone. For widely publicized events (e.g. Meta privacy), the model's pre-trained knowledge is sufficient.

---

## Data

- **Companies:** Apple, Microsoft, Google, Amazon, Meta
- **Filing type:** 10-K (Annual Report)
- **Source:** SEC EDGAR API (no API key required)
- **Total chunks:** 569 across 5 companies
- **Chunk size:** 500 words with 50-word overlap

---

## Stretch Goals (In Progress)

- [ ] Streamlit frontend UI
- [ ] BERTopic evaluation for automated keyword discovery
- [ ] Docker containerization
- [ ] Redis caching layer
- [ ] Logging and monitoring

---

## License

MIT
