
from fastapi import FastAPI, Query
from typing import Optional, Dict, Any
import json
import os

app = FastAPI(title="Agent 2 – News Retriever")

# Use container path to mounted data directory
DATA_PATH = os.getenv("DATA_PATH", os.path.join(os.getcwd(), "data", "mock_news.json"))
DEFAULT_TOPIC = os.getenv("NEWS_TOPIC", "Quantum Computing")

# Cursor per topic to simulate round-robin latest
topic_cursor: Dict[str, int] = {}

def load_data() -> Dict[str, Any]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

MOCK_NEWS = load_data()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/article")
def get_article(topic: Optional[str] = Query(default=DEFAULT_TOPIC)):
    items = MOCK_NEWS.get(topic, [])
    if not items:
        return {
            "topic": topic,
            "title": f"No articles for topic: {topic}",
            "content": "Neutral placeholder content.",
            "url": None
        }
    idx = topic_cursor.get(topic, 0)
    article = items[idx % len(items)]
    topic_cursor[topic] = (idx + 1) % len(items)
    return {
        "topic": topic,
        "title": article.get("title"),
        "content": article.get("content"),
        "url": article.get("url")
    }
