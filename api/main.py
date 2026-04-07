from fastapi import FastAPI
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from config import EMBEDDING_MODEL, CHUNKS_PATH, VLLM_BASE_URL, VLLM_API_KEY, VLLM_MODEL, VLLM_MAX_TOKENS, VLLM_TEMPERATURE, VLLM_TOP_P
from sentence_transformers import SentenceTransformer
from rag.vector_store import load_index
from rag.retriever import retrieve
import json
from openai import OpenAI
from api.schemas import QueryResponse, ErrorResponse

# loads model and index and stores them in app state so that you can access them with out reloading every request
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.model = SentenceTransformer(EMBEDDING_MODEL)
    app.state.index = load_index()
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        app.state.chunks = json.load(f)

    yield 

app = FastAPI(lifespan=lifespan)

# 
def format_context(chunks: list) -> str:
    formatted_list = []

    for chunk in chunks:
        chunk_text = chunk['text']
        formatted_list.append(chunk_text)

    joined_text = "\n\n".join(formatted_list)

    return joined_text

def call_vllm(context: str, query: str) -> dict:
    system_prompt = """
    You are a financial analyst. Analyze the following SEC filing excerpts and respond ONLY with valid JSON in this exact format:
    {
        "company": "company name",
        "company_ticker: "company stock ticker",
        "summary": "2-3 sentence summary",
        "sentiment": "positive or negative or neutral",
        "risks": ["risk 1", "risk 2", "risk 3"]
    }
    Do not include any text outside the JSON object.
    """

    user_prompt = f"""
    Context from SEC filings: 
    {context}

    Question: {query}
    """

    client = OpenAI(
        base_url=VLLM_BASE_URL,
        api_key=VLLM_API_KEY
    )

    response = client.chat.completions.create(
        model=VLLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_tokens=VLLM_MAX_TOKENS,
        temperature=VLLM_TEMPERATURE,
        top_p=VLLM_TOP_P
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "company": "unknown",
            "company_ticker": "unknown",
            "summary": content,
            "sentiment": "neutral",
            "risks": ["Could not parse structured output"]
        }

@app.get("/query", response_model=QueryResponse)
async def query(q: str):
    chunks = retrieve(q)
    context = format_context(chunks)
    results = call_vllm(context, q)
    return JSONResponse(content=results)
