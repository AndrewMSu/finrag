import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from config import CHUNKS_PATH, INDEX_PATH, EMBEDDING_MODEL

# Loads in chunks and extract text to convert into faiss.index
def build_index() -> None:
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    
    texts = []
    for chunk in chunks:
        text = chunk["text"]
        texts.append(text)

    model = SentenceTransformer(EMBEDDING_MODEL)

    vectors = model.encode(texts, show_progress_bar=True)
    
    vectors = vectors.astype(np.float32)

    dimension = vectors.shape[1]

    index = faiss.IndexFlatL2(dimension)
    index.add(vectors)
    
    faiss.write_index(index, str(INDEX_PATH))

    print(f"Total vectors indexed: {index.ntotal}")

# Reads index from disk and returns it
def load_index() -> faiss.IndexFlatL2:
    index = faiss.read_index(str(INDEX_PATH))
    return index