# ChatRank Algorithms

## 1. Text preprocessing

For a document text `D`:

1. `N(D) = lowercase(trim(whitespace(D)))`
2. `T(D) = tokenize(N(D))`
3. remove English stop words when enabled;
4. lemmatize with WordNet when available;
5. Porter-stem with NLTK when enabled.

The result is used for ranking only. Display content retains the original text.

## 2. TF-IDF

For term `t`, document `d`, and document collection `D`:

- `TF(t,d)` is term frequency in `d`;
- `IDF(t,D) = log((1 + N) / (1 + df(t))) + 1`;
- `TF-IDF(t,d) = TF(t,d) × IDF(t,D)`.

Scikit-learn's `TfidfVectorizer` uses this weighted vector representation.

## 3. Cosine similarity

`cos(q,d) = dot(q,d) / (norm(q) × norm(d))`

The query and document vectors are built in the same fitted TF-IDF vocabulary.

## 4. Exact term score

Let `Q_unique` be the unique preprocessed query terms and let `V` be the fitted unigrams.

`term_score(d,q) = sum(weight(d,t) for t in Q_unique if t ∈ V) / |Q_unique|`

This avoids substring matches and avoids independently counting both a unigram and a matching bigram.

## 5. Combined ranking

`combined(d,q) = alpha × cosine(d,q) + (1-alpha) × term_score(d,q)`

Default `alpha = 0.6`. `cosine` mode uses alpha 1.0 and `tfidf` mode uses alpha 0.0.

Documents are sorted by descending rounded combined score.

## 6. Precision and recall

For relevant set `R` and top-k retrieved set `A`:

- `Precision@k = |R ∩ A| / |A|`
- `Recall@k = |R ∩ A| / |R|`
- `F1@k = 2 × Precision × Recall / (Precision + Recall)`

## 7. Average precision

At every relevant hit position `i`:

`precision@i = relevant_hits@i / i`

`AP = sum(precision@i for relevant hits) / |R|`

## 8. MAP and MRR

- `MAP = mean(AP for all evaluation queries)`
- `RR = 1 / first_relevant_result_position`, or 0 if none;
- `MRR = mean(RR for all evaluation queries)`
