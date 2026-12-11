# ChatRank Implementation Review

## Implemented

- Exact normalized query-token matching in TF-IDF term scoring.
- Configurable stop-word removal, Porter stemming, and optional WordNet lemmatization.
- Raw cosine and exact term scores with a transparent combined formula.
- Pydantic and Express validation for queries, counts, ranking methods, and alpha.
- Cache keys that include requested result count.
- Bounded page extraction with public-address and redirect checks.
- Gemini context supplied from retrieved snippets.
- Safe React text highlighting without `dangerouslySetInnerHTML`.
- Local precision, recall, F1, AP, RR, MAP, and MRR implementation.
- Mocked offline API and ranking tests.
- Reproducible project virtual environment and pinned Gemini dependency family.

## Important implementation facts

- Ranking scores are not universal probabilities.
- Cosine and term scores are recalculated for each returned SerpApi result set.
- Page extraction is enabled by `ENABLE_PAGE_EXTRACTION=true` but remains a bounded optional enhancement.
- Gemini answers are supplied with at most five source records and clearly identify general answers when context is unavailable.
- Live SerpApi and Gemini success requires valid credentials and network access.

## Remaining limitations

- The content extraction method is lexical and network-dependent.
- No persistent inverted index or trained semantic embedding model is included.
- Live relevance judgments and precision/recall for real queries require an academic-labelled dataset.
- The legacy frontend remains secondary and should be kept for compatibility rather than primary demonstration.
