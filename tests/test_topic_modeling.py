import sys
sys.path.insert(0, '/data/huggingface/projects/finrag')
import json
from evaluation.topic_modeling import run_topic_modeling

# load chunks
with open('/data/huggingface/projects/finrag/rag/index/chunks.json') as f:
    chunks = json.load(f)

# run topic modeling
topics = run_topic_modeling(chunks)

# print results
print(f"Total topics discovered: {len(topics)}")
for topic_id, data in list(topics.items())[:5]:  # show first 5 topics
    print(f"\n{topic_id}")
    print(f"  Count: {data['count']}")
    print(f"  Companies: {data['companies']}")
    print(f"  Keywords: {data['keywords'][:5]}")  # show top 5 keywords