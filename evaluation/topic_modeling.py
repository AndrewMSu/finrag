from bertopic import BERTopic
from sklearn.feature_extraction.text import CountVectorizer

def run_topic_modeling(chunks: list) -> dict:
    documents = [chunk["text"] for chunk in chunks]
    
    vectorizer = CountVectorizer(stop_words="english", min_df=2)
    topic_model = BERTopic(vectorizer_model=vectorizer)
    topics, probs = topic_model.fit_transform(documents)

    topic_data = {}

    for topic in set(topics):
        if topic == -1:
            continue
        keywords = [word for word, score in topic_model.get_topic(topic)]

        companies = list(set(
            chunks[i]["company"]
            for i, t in enumerate(topics)
            if t == topic
        ))
        topic_data[f"topic_{topic}"] = {
            "keywords": keywords,
            "count": topics.count(topic),
            "companies": companies
        }

    return topic_data
    