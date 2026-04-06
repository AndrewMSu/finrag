import sys
sys.path.insert(0, '/data/huggingface/projects/finrag')

from rag.retriever import retrieve
results = retrieve("what are the main risks facing Apple?")
for r in results:
    print(r['company'])
    print(r['text'][:200])
    print("---")