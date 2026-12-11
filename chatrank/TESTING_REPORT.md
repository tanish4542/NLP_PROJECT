# ChatRank Testing Report

## Automated tests

The implementation includes Python tests for ranking, preprocessing, Pydantic API validation, cache keys, metrics, and mocked external responses. Node Jest tests cover search/chatbot proxy behavior and Express validation. The modern frontend is verified with strict TypeScript and a Vite production build.

No live paid search or Gemini API call is used as an automated test dependency.

## Commands

```bash
cd python-service
source .venv/bin/activate
python -m pytest -q

cd ../node-backend
npm test -- --runInBand

cd ../modern-frontend
npm run build

cd ../frontend
CI=true npm test -- --watchAll=false --runInBand
```

## Implemented test coverage

- normal, punctuation, whitespace, special-character, and unmatched queries;
- numbers and hyphenated technical terms;
- duplicate and empty documents;
- exact query-term behavior;
- stemming and lemmatization fallback;
- cosine, TF-IDF term, and combined score behavior;
- invalid alpha/ranking/count values;
- precision, recall, F1, average precision, reciprocal rank, MAP, and MRR;
- cache keys with different result counts;
- Express search/chatbot proxy and timeout behavior;
- mocked external API responses.

## Reproducible sample evaluation

`python-service/sample_evaluation.json` contains a small local labelled collection and manually fixed ranking order. It is test demonstration data, not measured Google search accuracy.

Run it with:

```bash
cd python-service
source .venv/bin/activate
python run_evaluation.py
```

Actual run result: P@3 and R@3/F1@3 vary by query; the sample produced MAP `0.875` and MRR `1.0`.

## Executed verification

- Python: 25 tests passed in the project `.venv`.
- Node: 11 Jest tests passed across search and chatbot routes.
- Modern frontend: strict TypeScript and Vite production build passed.
- Legacy frontend: 3 tests passed; production build passed after the Axios Jest mapping and selector fix.
- Live local health: Python, Node, and Vite all returned successfully.
- Live SerpApi search: returned 8 ranked results for `machine learning applications`.
- Live Gemini chat: returned a context-grounded answer after updating the model identifier to `gemini-2.5-flash`.
