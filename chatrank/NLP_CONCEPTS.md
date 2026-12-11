# ChatRank NLP Concepts

## Text preprocessing

The ranking pipeline is implemented in `python-service/preprocessing.py`. It:

1. lowercases text;
2. normalizes whitespace and underscores;
3. extracts alphanumeric, hyphenated, and numeric tokens;
4. removes scikit-learn English stop words when enabled;
5. applies Porter stemming when enabled;
6. applies WordNet lemmatization when enabled and when resources are locally available.

WordNet resources are attempted automatically and missing resources fall back to the original token. Stemming and stop words can also be disabled with environment variables.

The original SerpApi title, URL, and snippet remain unchanged for display. Preprocessing is used only to produce ranking text.

## Vectorization and TF-IDF

`TfidfVectorizer` creates a vocabulary of unigrams and bigrams with a maximum of 5,000 features. It is fitted on the returned document set for each query. TF-IDF weights are not learned once in a persistent corpus; they are recalculated for each result set.

## Cosine similarity

For query vector q and document vector d:

`cosine(q,d) = (q · d) / (||q|| × ||d||)`

It is calculated with scikit-learn and remains in `[0,1]` for non-negative TF-IDF vectors.

## Exact term score

For unique preprocessed query terms that are complete unigrams in the vocabulary:

`term_score(d,q) = sum(TF-IDF(d,t) for t in exact query terms) / number_of_unique_query_terms`

Bigrams contribute only to cosine similarity, preventing query unigram and bigram matches from being counted twice.

## Combined score

`combined = alpha * cosine + (1-alpha) * term_score`

The default alpha is 0.6. No result-set-wide min-max score manipulation is applied to the cosine or term score.

## Query suggestion

RapidFuzz compares the complete query with a short fixed set of demonstration queries. This is a limited spelling-suggestion feature, not a general language spell checker.

## Generative NLP

Gemini receives the question and up to five retrieved source snippets. It is instructed not to invent URLs or citations and to state when retrieved context is insufficient. Without context or API connectivity, the service returns a source-snippet summary or a configuration/network fallback.

## Evaluation

The project implements precision, recall, F1, average precision, reciprocal rank, MAP, and MRR. The sample labelled data is local demonstration data and is not a claim about overall Google search quality.
