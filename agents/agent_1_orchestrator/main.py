
import os
import time
import uuid
import requests
import psycopg2
from datetime import datetime, timezone

# Load shared config via env (docker-compose passes env vars)
DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "triage_db")
DB_USER = os.getenv("DB_USER", "user")
DB_PASS = os.getenv("DB_PASS", "password")
DB_PORT = int(os.getenv("DB_PORT", "5432"))

RUN_INTERVAL_SECS = int(os.getenv("RUN_INTERVAL_SECS", "10"))
STOP_AFTER_CYCLES = os.getenv("STOP_AFTER_CYCLES", "3")
STOP_AFTER_CYCLES = None if isinstance(STOP_AFTER_CYCLES, str) and STOP_AFTER_CYCLES.lower() == "none" else int(STOP_AFTER_CYCLES)

RETRIEVER_URL = os.getenv("RETRIEVER_URL", "http://agent2:8000")
ANALYST_URL   = os.getenv("ANALYST_URL", "http://agent3:8001")

NEWS_TOPIC = os.getenv("NEWS_TOPIC", "Quantum Computing")

SESSION_TS = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def connect_db():
    conn = psycopg2.connect(
        host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS, port=DB_PORT
    )
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS triage_results (
                id SERIAL PRIMARY KEY,
                run_ts TIMESTAMP NOT NULL,
                req_id TEXT NOT NULL,
                topic TEXT NOT NULL,
                title TEXT NOT NULL,
                url TEXT,
                score REAL NOT NULL,
                category TEXT NOT NULL CHECK (category IN ('HIGH PRIORITY','LOW PRIORITY'))
            );
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_triage_by_category ON triage_results(category);")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_triage_by_ts ON triage_results(run_ts);")
    return conn

def fetch_article(topic: str):
    r = requests.get(f"{RETRIEVER_URL}/article", params={"topic": topic}, timeout=10)
    r.raise_for_status()
    return r.json()

def analyze_content(content: str):
    r = requests.post(f"{ANALYST_URL}/analyze", json={"content": content}, timeout=10)
    r.raise_for_status()
    return r.json()

def insert_result(conn, run_ts, req_id, topic, title, url, score, category):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO triage_results (run_ts, req_id, topic, title, url, score, category)
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (run_ts, req_id, topic, title, url, score, category))

def main():
    print(f"Starting Orchestrator (session {SESSION_TS})")
    conn = connect_db()
    cycles = 0
    try:
        while True:
            run_ts = datetime.now(timezone.utc)
            print(f"[{run_ts.isoformat()}] cycle start (session {SESSION_TS})")

            req_id = str(uuid.uuid4())
            # Call Agent 2
            art = fetch_article(NEWS_TOPIC)
            title = art.get("title")
            content = art.get("content", "")
            url = art.get("url")

            # Call Agent 3
            analysis = analyze_content(content)
            score = float(analysis["score"])
            category = analysis["category"]

            insert_result(conn, run_ts, req_id, NEWS_TOPIC, title, url, score, category)
            print(f"  ✓ [{NEWS_TOPIC}] '{title}' => score={score:.2f}, category={category}")

            cycles += 1
            if STOP_AFTER_CYCLES is not None and cycles >= STOP_AFTER_CYCLES:
                print(f"[{run_ts.isoformat()}] Completed {cycles} cycles; stopping.")
                break

            time.sleep(RUN_INTERVAL_SECS)
    finally:
        conn.close()
        print("Orchestrator stopped.")

if __name__ == "__main__":
    main()
