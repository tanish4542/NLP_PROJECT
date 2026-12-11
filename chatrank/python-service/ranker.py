"""
TF-IDF ranking logic: cosine similarity and TF-IDF term scoring.

The term score is the mean exact-match TF-IDF weight of unique preprocessed
query terms found as complete unigrams in the document vector. Bigrams remain
part of TF-IDF cosine similarity but are never double-counted in the term score.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Tuple

from preprocessing import preprocess_text, tokenize

def tokenize_query(query: str) -> List[str]:
    """Return unique normalized, exact-match query terms."""
    processed = preprocess_text(query)
    return list(dict.fromkeys(tokenize(processed)))

def compute_ranking_metrics(
    query: str,
    documents: List[str],
    alpha: float = 0.6
) -> Tuple[List[float], List[float], List[float]]:
    """
    Compute cosine similarity and TF-IDF term scores for documents.
    
    Args:
        query: Search query string
        documents: List of document texts (preprocessed)
        alpha: Weight for combined score (alpha * cosine + (1-alpha) * tfidf)
    
    Returns:
        Tuple of (cosine_scores, tfidf_term_scores, combined_scores)
    """
    if not 0.0 <= float(alpha) <= 1.0:
        raise ValueError("alpha must be between 0.0 and 1.0")
    if not documents or all(not doc for doc in documents):
        return [0.0] * len(documents), [0.0] * len(documents), [0.0] * len(documents)
    
    # Filter out empty documents for vectorization
    valid_docs = []
    valid_indices = []
    for i, doc in enumerate(documents):
        if doc and len(doc.strip()) > 0:
            prepared = preprocess_text(doc)
            if prepared:
                valid_docs.append(prepared)
                valid_indices.append(i)
    
    if not valid_docs:
        return [0.0] * len(documents), [0.0] * len(documents), [0.0] * len(documents)
    
    # Build TF-IDF vectorizer
    prepared_documents = valid_docs
    prepared_query = preprocess_text(query)
    if not prepared_query:
        return [0.0] * len(documents), [0.0] * len(documents), [0.0] * len(documents)

    vectorizer = TfidfVectorizer(
        stop_words='english',
        ngram_range=(1, 2),
        max_features=5000
    )
    try:
        doc_vectors = vectorizer.fit_transform(prepared_documents)
    except ValueError:
        return [0.0] * len(documents), [0.0] * len(documents), [0.0] * len(documents)
    query_vector = vectorizer.transform([prepared_query])
    
    # Compute cosine similarity
    cosine_sims = cosine_similarity(query_vector, doc_vectors).flatten()
    
    # Compute TF-IDF term score for each document
    # For each query token, sum its TF-IDF value in the document
    query_tokens = tokenize_query(query)
    tfidf_term_scores = []
    feature_names = vectorizer.get_feature_names_out()
    doc_vectors_dense = doc_vectors.toarray()
    unigram_features = {feature for feature in feature_names if " " not in feature}
    feature_to_index = {feature: i for i, feature in enumerate(feature_names)}
    
    for doc_vec in doc_vectors_dense:
        score = 0.0
        for token in query_tokens:
            if token in unigram_features:
                index = feature_to_index[token]
                score += float(doc_vec[index])
        tfidf_term_scores.append(score / len(query_tokens) if query_tokens else 0.0)
    
    # Create full lists with zeros for invalid documents
    full_cosine = [0.0] * len(documents)
    full_tfidf = [0.0] * len(documents)
    
    for idx, valid_idx in enumerate(valid_indices):
        full_cosine[valid_idx] = float(cosine_sims[idx])
        full_tfidf[valid_idx] = float(tfidf_term_scores[idx])
    
    cosine_scores = [float(max(0.0, min(1.0, score))) for score in full_cosine]
    tfidf_scores = [float(max(0.0, min(1.0, score))) for score in full_tfidf]
    
    # Compute combined scores
    combined_scores = [
        alpha * cos + (1 - alpha) * tfidf
        for cos, tfidf in zip(cosine_scores, tfidf_scores)
    ]
    
    return cosine_scores, tfidf_scores, combined_scores

def normalize_scores(scores: List[float]) -> List[float]:
    """
    Min-max normalization to 0..1 range.
    If all scores are the same, return as-is (or all 0.5).
    """
    if not scores:
        return []
    
    min_score = min(scores)
    max_score = max(scores)
    
    if max_score == min_score:
        # All scores are the same, return normalized to 0.5 or keep original
        return [0.5 if s > 0 else 0.0 for s in scores]
    
    normalized = [(s - min_score) / (max_score - min_score) for s in scores]
    return normalized

def rank_documents(
    query: str,
    results: List[Dict],
    alpha: float = 0.6
) -> List[Dict]:
    """
    Rank documents by computing metrics and sorting by combined score.
    
    Args:
        query: Search query
        results: List of result dicts with 'text' field
        alpha: Weight for combined score
    
    Returns:
        List of results with added 'cosine_score', 'tfidf_term_score', 'combined_score'
    """
    # Extract document texts
    documents = [r.get('text', '') or '' for r in results]
    
    # Compute metrics
    cosine_scores, tfidf_scores, combined_scores = compute_ranking_metrics(
        query, documents, alpha
    )
    
    # Add scores to results
    for i, result in enumerate(results):
        result['cosine_score'] = round(cosine_scores[i], 4)
        result['tfidf_term_score'] = round(tfidf_scores[i], 4)
        result['combined_score'] = round(combined_scores[i], 4)
    
    # Sort by combined score (descending)
    results.sort(key=lambda x: x['combined_score'], reverse=True)
    
    return results

