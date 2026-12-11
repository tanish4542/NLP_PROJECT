# ChatRank Viva Preparation

## 1. Project introduction

ChatRank is a live web-search and document-ranking application that combines SerpApi retrieval, TF-IDF and cosine similarity, bounded page extraction, and Gemini text generation. It demonstrates traditional Information Retrieval and selected NLP preprocessing in a working full-stack system.

## 2. Problem statement

General search engines retrieve web pages, but a small academic system can demonstrate how a query is preprocessed, documents are represented numerically, relevance is scored, and an explanation is generated.

## 3. Objectives

- retrieve web results;
- preprocess user and document text;
- represent text with TF-IDF vectors;
- rank documents by cosine and exact term evidence;
- return a concise explanation;
- demonstrate sample IR evaluation.

## 4. Architecture

Modern React UI → Express gateway → FastAPI service → SerpApi/Gemini.

## 5. Technology stack

- React and TypeScript for UI;
- Express for gateway validation and proxying;
- FastAPI and Pydantic for service validation;
- scikit-learn for TF-IDF and cosine similarity;
- NLTK for Porter stemming and optional WordNet lemmatization;
- SerpApi for live web retrieval;
- Gemini for optional generative explanation;
- BeautifulSoup for bounded content extraction.

## 6. Complete workflow

1. the user submits a query;
2. Express validates it;
3. FastAPI validates it again;
4. SerpApi is queried;
5. snippets or extracted text are selected;
6. text is normalized and stemmed or lemmatized;
7. TF-IDF vectors are fitted for the result set;
8. cosine and exact term scores are calculated;
9. documents are sorted with the combined score;
10. Gemini is asked to explain using the retrieved snippets;
11. the UI renders safe text and scores.

## 7. Main advantages

- transparent and explainable lexical ranking;
- multiple ranking modes;
- context supplied to the chatbot;
- bounded extraction and no unsafe HTML rendering;
- deterministic unit tests and a small evaluation dataset.

## 8. Limitations

- TF-IDF is lexical, not semantic;
- live rankings depend on SerpApi;
- the vectorizer is refitted for each result set;
- extraction is optional and network-dependent;
- Gemini may be unavailable;
- sample MAP/MRR values do not represent Google-scale evaluation.

## 9. Thirty viva questions

1. **What does ChatRank do?** It retrieves web results and ranks their text using TF-IDF and cosine similarity.
2. **Why is it an IR project?** It implements retrieval, indexing-like vectorization, relevance scoring, and ranking.
3. **What is an inverted index?** A term-to-document mapping; it is not implemented persistently in this project.
4. **What is TF-IDF?** A term weighting method combining term frequency and inverse document frequency.
5. **What is term frequency?** The relative frequency of a term in a document.
6. **What is IDF?** A measure of how rare a term is across documents.
7. **How are documents represented?** As sparse TF-IDF vectors.
8. **What is cosine similarity?** The angle similarity of two TF-IDF vectors.
9. **Why cosine rather than Euclidean distance?** It reduces the effect of document-length differences.
10. **What are stop words?** Common words such as “the” that usually contribute little to ranking.
11. **What is stemming?** Removing inflectional endings, for example running to run.
12. **What is lemmatization?** Mapping words to dictionary lemmas using linguistic knowledge.
13. **Which stemmer is used?** NLTK PorterStemmer.
14. **Which lemmatizer is used?** NLTK WordNetLemmatizer when WordNet is available.
15. **What happens if WordNet is missing?** The lemmatization step is skipped and the token remains available.
16. **What is the exact term score?** The mean exact-match TF-IDF weight of unique preprocessed query terms.
17. **Why avoid substring matching?** It incorrectly considers words such as “art” and “party” related.
18. **Why avoid double counting?** Unigrams and bigrams are not added separately to the custom term score.
19. **What is the combined score?** `0.6*cosine + 0.4*term_score` by default.
20. **What does alpha mean?** The weight assigned to cosine similarity.
21. **Are scores probabilities?** No. They are ranking values, not probability estimates.
22. **How are documents sorted?** Descending by combined score.
23. **What happens on zero-vector input?** The system safely returns zero scores.
24. **What is precision?** Relevant retrieved items divided by all retrieved items.
25. **What is recall?** Relevant retrieved items divided by all known relevant items.
26. **What is F1?** The harmonic mean of precision and recall.
27. **What is MAP?** The mean of average precision across evaluated queries.
28. **What is MRR?** The mean reciprocal rank of the first relevant result.
29. **Does Gemini provide retrieval evidence?** It receives retrieved snippets and is instructed to use and cite only context factually, without inventing URLs.
30. **What are the remaining limitations?** External API dependence, lexical rather than semantic matching, and limited local evaluation data.

## Likely follow-ups

- Why is TF-IDF fitted per result set rather than a prebuilt corpus?
- How would a persistent inverted index improve this system?
- How would you add an evaluation relevance file for live queries?
- What safeguards prevent unsafe page extraction?
- How would embeddings differ from TF-IDF?
