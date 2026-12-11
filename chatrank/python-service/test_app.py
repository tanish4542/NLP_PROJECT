import pytest
from fastapi.testclient import TestClient

import app as app_module
from cache import Cache


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("ENABLE_PAGE_EXTRACTION", "false")
    monkeypatch.setattr(
        app_module,
        "search_serpapi",
        lambda query, num_results: {
            "organic_results": [
                {
                    "title": "Machine Learning Basics",
                    "link": "https://example.com/ml",
                    "snippet": "Machine learning uses models trained from data.",
                },
                {
                    "title": "Cooking",
                    "link": "https://example.com/cooking",
                    "snippet": "Cooking recipes for vegetables.",
                },
            ]
        },
    )
    monkeypatch.setattr(
        app_module,
        "get_ai_answer",
        lambda query, context_documents=None: "Deterministic test answer.",
    )
    return TestClient(app_module.app)


@pytest.mark.parametrize(
    ("payload", "status"),
    [
        ({"query": ""}, 422),
        ({"query": "   "}, 422),
        ({"query": "test", "num_results": 0}, 422),
        ({"query": "test", "num_results": 21}, 422),
        ({"query": "test", "ranking": "unknown"}, 422),
        ({"query": "test", "alpha": -0.1}, 422),
        ({"query": "test", "alpha": 1.1}, 422),
    ],
)
def test_search_validation(client, payload, status):
    response = client.post("/search", json=payload)
    assert response.status_code == status


def test_normal_search_is_sorted_and_deterministic(client):
    first = client.post("/search", json={"query": "machine learning"}).json()
    second = client.post("/search", json={"query": "machine learning"}).json()
    assert first["no_results"] is False
    assert first["results"][0]["combined_score"] >= first["results"][1]["combined_score"]
    assert first["results"] == second["results"]


def test_chatbot_validation_and_context(client):
    response = client.post(
        "/chatbot",
        json={
            "query": "Explain machine learning",
            "context_documents": [{"title": "Source", "snippet": "Machine learning"}],
        },
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "Deterministic test answer."


def test_cache_keys_include_result_count():
    cache = Cache(ttl_seconds=60)
    cache.set("serpapi", "machine learning|num=5", {"count": 5})
    cache.set("serpapi", "machine learning|num=10", {"count": 10})
    assert cache.get("serpapi", "machine learning|num=5")["count"] == 5
    assert cache.get("serpapi", "machine learning|num=10")["count"] == 10
