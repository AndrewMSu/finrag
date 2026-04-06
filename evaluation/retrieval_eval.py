import json
import sys
sys.path.insert(0, '/data/huggingface/projects/finrag')
from config import TOP_K
from rag.retriever import retrieve
from api.main import call_vllm

TEST_QUERIES = [
    {
        "query": "what are Apple's main risks?",
        "keywords": ["supply chain", "cybersecurity", "intellectual property", "geopolitical"],
        "company": "Apple"
    },
    {
        "query": "what is Microsoft's cloud revenue?",
        "keywords": ["azure", "intelligent cloud", "commercial cloud", "office 365"],
        "company": "Microsoft"
    },
    {
        "query": "what are Google's advertising risks?",
        "keywords": ["search advertising", "youtube", "antitrust", "gdpr"],
        "company": "Google"
    },
    {
        "query": "what is Amazon's AWS strategy?",
        "keywords": ["aws", "amazon web services", "cloud infrastructure", "ec2"],
        "company": "Amazon"
    },
    {
        "query": "what are Meta's privacy risks?",
        "keywords": ["gdpr", "data privacy", "ftc", "cambridge analytica"],
        "company": "Meta"
    }
]

def evaluate_retrieval(test_queries: list) -> dict:
    results = []

    for test in test_queries:
        query = test["query"]
        keywords = test["keywords"]

        retrieved_chunks = retrieve(query)
        
        relevant_count = 0 
        for chunk in retrieved_chunks:
            chunk_text = chunk['text'].lower()
            if any(keyword.lower() in chunk_text for keyword in keywords):
                relevant_count += 1
        
        score = relevant_count / TOP_K

        results.append({
            "query": query,
            "company": test["company"],
            "relevant_chunks": relevant_count,
            "score": score
        })

    overall_score = sum(r['score'] for r in results) / len(results)

    return {
        "results": results,
        "overall_score": overall_score
    }

def evaluate_no_rag(test_queries: list) -> dict:
    results = []

    for test in test_queries:
        query = test["query"]
        keywords = test["keywords"]

        response = call_vllm("", query)
        response_text = (response["summary"] + " " + " ".join(response["risks"])).lower()

        is_relevant = any(keyword.lower() in response_text for keyword in keywords)
        score = 1 if is_relevant else 0

        results.append({
            "query": query,
            "company": test["company"],
            "relevant_chunks": is_relevant,
            "score": score
        })

    overall_score = sum(r['score'] for r in results) / len(results)

    return {
        "results": results,
        "overall_score": overall_score
    }

def run_evaluation() -> None:
    rag_results = evaluate_retrieval(TEST_QUERIES)
    no_rag_results = evaluate_no_rag(TEST_QUERIES)

    print(f"\n{'Query':<40} {'RAG Score':<15} {'No-RAG Score':<15}")
    print("-" * 70)

    for rag, no_rag in zip(rag_results['results'], no_rag_results['results']):
        print(f"{rag['query'][:38]:<40} {rag['score']:<15.2f} {no_rag['score']:<15.2f}")

    print("-" * 70)
    print(f"{'Overall':<40} {rag_results['overall_score']:<15.2f} {no_rag_results['overall_score']:<15.2f}")

    output = {
        "rag": rag_results,
        "no_rag": no_rag_results
    }

    with open('/data/huggingface/projects/finrag/evaluation_results.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2)
    
    print("\nResults saved to evaluation_results.json")


if __name__ == "__main__":
    run_evaluation()