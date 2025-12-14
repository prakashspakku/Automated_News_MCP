
from fastapi.testclient import TestClient
import os

from agents.agent_3_analyst.main import app

client = TestClient(app)

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    j = r.json()
    assert j["status"] == "ok"
    assert float(j["threshold"]) == float(os.getenv("HIGH_PRIORITY_THRESHOLD", "0.5"))

def test_analyze_high_positive():
    payload = {"content": "Excellent great success with improved efficiency and strong reliability!"}
    r = client.post("/analyze", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert -1.0 <= j["score"] <= 1.0
    assert j["category"] in ("HIGH PRIORITY", "LOW PRIORITY")
    # Expect HIGH PRIORITY given the strong positive tone
    assert j["category"] == "HIGH PRIORITY"

def test_analyze_high_negative():
    payload = {"content": "Terrible failure, crisis and scandal with significant risk and outages."}
    r = client.post("/analyze", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert -1.0 <= j["score"] <= 1.0
    assert j["category"] in ("HIGH PRIORITY", "LOW PRIORITY")
    # Expect HIGH PRIORITY given strong negative tone (abs(score) >= threshold)
    assert j["category"] == "HIGH PRIORITY"

def test_analyze_low_priority_neutral():
    payload = {"content": "Balanced overview mentioning benefits and limitations without strong sentiment."}
    r = client.post("/analyze", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert -1.0 <= j["score"] <= 1.0
    assert j["category"] in ("HIGH PRIORITY", "LOW PRIORITY")
    assert j["category"] == "LOW PRIORITY"
