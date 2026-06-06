from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def search_documents(query, documents):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform(documents + [query])
    similarity = cosine_similarity(vectors[-1], vectors[:-1])
    best_index = similarity.argmax()
    return documents[best_index]