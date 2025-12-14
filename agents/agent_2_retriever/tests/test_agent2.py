
import os
from fastapi.testclient import TestClient

# Import the FastAPI app from Agent 2
from agents.agent_2_retriever.main import app, MOCK_NEWS

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_article_positive_round_robin():
    # Use default topic (or override via query)
    topic = "Quantum Computing"
    assert topic in MOCK_NEWS
    # First call: first article
    r1 = client.get(f"/article?topic={topic}")
    assert r1.status_code == 200
    j1 = r1.json()
    assert j1["topic"] == topic
    assert "title" in j1 and "content" in j1

    # Second call: second article (round-robin)
    r2 = client.get(f"/article?topic={topic}")
    assert r2.status_code == 200
    j2 = r2.json()
    assert j2["topic"] == topic
    assert j2["title"] != j1["title"]

def test_article_fallback_for_unknown_topic():
    r = client.get("/article?topic=UnknownTopicXYZ")
    assert r.status_code == 200
    j = r.json()
    assert j["topic"] == "UnknownTopicXYZ"
    assert j["content"] == "Neutral placeholder content."
    assert j["title"].startswith("No articles for topic:")
