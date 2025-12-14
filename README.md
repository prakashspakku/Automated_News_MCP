
# Automated News & Sentiment Triage (MCP-style 3-Agent System)

Three agents continuously process news articles, analyze sentiment, and decide where to log the result (`HIGH PRIORITY` vs `LOW PRIORITY`) using PostgreSQL as the central store.

## Architecture

- **Agent 1 – Orchestrator & Logger**
  - Triggers every N seconds.
  - Calls Agent 2 to fetch an article for `NEWS_TOPIC`.
  - Calls Agent 3 to analyze sentiment (VADER).
  - Writes `(title, score, category)` to Postgres.

- **Agent 2 – Data Retriever (FastAPI)**
  - Serves mock articles from `data/mock_news.json`.

- **Agent 3 – Sentiment Analyst (FastAPI + NLTK VADER)**
  - Accepts article content, returns `compound` score and category.
  - Rule: `|score| >= HIGH_PRIORITY_THRESHOLD` => HIGH PRIORITY, else LOW PRIORITY.

## Quick Start

```bash
docker compose up --build
```

You will see the orchestrator log each cycle and Postgres get populated.

### Inspect the DB

```bash
docker exec -it db psql -U user -d triage_db -c "SELECT run_ts, topic, title, score, category FROM triage_results ORDER BY run_ts DESC LIMIT 10;"
```

### Test the Services

- Agent 2 (Retriever):
  ```bash
  curl http://localhost:8000/article?topic=Quantum%20Computing
  ```

- Agent 3 (Analyst):
  ```bash
  curl -X POST http://localhost:8001/analyze     -H "Content-Type: application/json"     -d '{"content":"Great success and improved efficiency with strong reliability."}'
  ```

## Configuration

Edit `config/settings.py` or use env vars via `docker-compose.yml`.
- `NEWS_TOPIC`: topic string (default: Quantum Computing)
- `RUN_INTERVAL_SECS`: orchestrator interval
- `STOP_AFTER_CYCLES`: demo stopper (set `None` to run indefinitely)
- `HIGH_PRIORITY_THRESHOLD`: 0.5 default for VADER `compound`

## Notes

- VADER lexicon is downloaded at Agent 3 startup if missing.
- For production:
  - Add deduplication by `(title+url)` hash.
  - Add retries/backoff for HTTP calls.
  - Consider RabbitMQ/Redis for messaging.
  - Secure secrets with Docker secrets or Vault.

## License

MIT (adjust as needed).
