
# Automated News & Sentiment Triage System (MCP-style 3-Agent Architecture)

Three agents continuously process news articles, analyze sentiment, and decide where to log the result (`HIGH PRIORITY` vs `LOW PRIORITY`) using PostgreSQL as the central store.

---

## 📐 Architecture Overview

```
[ Orchestrator (Agent 1) ] ---> [ Retriever API (Agent 2) ] ---> [ Analyst API (Agent 3) ]
       |                                |                                |
       |                                |                                |
       +-------------------------------> PostgreSQL <--------------------+
```

- **Agent 1 (Orchestrator)**: Central controller, triggers every N seconds, calls Agent 2 & 3, writes results to DB.
- **Agent 2 (Retriever)**: FastAPI microservice serving news articles (mock or real API).
- **Agent 3 (Analyst)**: FastAPI microservice performing sentiment analysis using NLTK VADER.

---

## ✅ Prerequisites

- Docker & Docker Compose installed
- Python 3.11+ (for local runs)
- Internet access for NLTK lexicon download (first run)

---

## 🚀 How to Run

### **Option 1: Docker Compose (Recommended)**

```bash
git clone <your-repo-url>
cd Automated-Triage-MCP
docker compose up --build
```

**Services:**
- **Postgres**: `localhost:5432`
- **Agent 2 (Retriever)**: `http://localhost:8000`
- **Agent 3 (Analyst)**: `http://localhost:8001`

**Check health:**
```bash
curl http://localhost:8000/health
curl http://localhost:8001/health
```

**Inspect DB:**
```bash
docker exec -it db psql -U user -d triage_db -c "SELECT run_ts, topic, title, score, category FROM triage_results ORDER BY run_ts DESC LIMIT 5;"
```

---

### **Option 2: Local Python Run**

1. Install dependencies:
```bash
pip install -r requirements.txt
python -c "import nltk; nltk.download('vader_lexicon')"
```

2. Start services manually:
```bash
uvicorn agents.agent_2_retriever.main:app --port 8000
uvicorn agents.agent_3_analyst.main:app --port 8001
python agents/agent_1_orchestrator/main.py
```

---

## 🧪 Testing

Run unit tests:
```bash
pytest -q
```

**Tests cover:**
- Agent 2: API endpoints & round-robin logic
- Agent 3: Sentiment scoring & category logic
- Agent 1: DB schema creation, HTTP calls (mocked)

---

## 🔄 CI/CD Overview

- **CI**: Lint (`flake8`), unit tests (`pytest`), Docker Compose integration checks
- **CD**: Multi-arch Docker image build & push to GHCR
- **Security**: Trivy scans for vulnerabilities
- **Release**: Auto GitHub release on tags (`v*.*.*`)

---

## ⚠️ Troubleshooting

- **NLTK Lexicon Missing**: Run `python -c "import nltk; nltk.download('vader_lexicon')"`
- **Port Conflicts**: Ensure ports 8000, 8001, 5432 are free
- **Docker Compose Fails**: Check Docker daemon status and rebuild with `--no-cache`

---

## 🔮 Next Steps

- Integrate real NewsAPI in Agent 2
- Add Slack/Teams notifications for HIGH PRIORITY
- Deploy to cloud (AWS ECS, Azure Container Apps, or Kubernetes)
