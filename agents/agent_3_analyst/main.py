
from fastapi import FastAPI
from pydantic import BaseModel
import os

# NLTK VADER sentiment
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

# Ensure the lexicon is available (safe for fresh containers)
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon')

sia = SentimentIntensityAnalyzer()

HIGH_PRIORITY_THRESHOLD = float(os.getenv("HIGH_PRIORITY_THRESHOLD", "0.5"))

app = FastAPI(title="Agent 3 – Sentiment Analyst")

class AnalyzeRequest(BaseModel):
    content: str

@app.get("/health")
def health():
    return {"status": "ok", "threshold": HIGH_PRIORITY_THRESHOLD}

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    # VADER returns a dict of scores; we use compound in [-1, 1]
    compound = sia.polarity_scores(req.content)["compound"]
    category = "HIGH PRIORITY" if abs(compound) >= HIGH_PRIORITY_THRESHOLD else "LOW PRIORITY"
    return {"score": compound, "category": category}
