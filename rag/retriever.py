import json
import numpy as np
from sentence_transformers import SentenceTransformer
from config import CHUNKS_PATH, EMBEDDING_MODEL, TOP_K
from rag.vector_store import load_index

# Takes plain english and converts it into a vector and searches FAISS index for the closest matching vectors and return text chunks that are related
def retrieve(query: str) -> list:
    index = load_index()

    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    model = SentenceTransformer(EMBEDDING_MODEL)

    query_vector = model.encode(query)
    query_vector = query_vector.astype(np.float32).reshape(1, -1)

    distances, indices = index.search(query_vector, TOP_K)

    results = []
    for idx in indices[0]:
        if idx < len(chunks):
            results.append(chunks[idx])

    return results