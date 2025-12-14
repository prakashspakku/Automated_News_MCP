
# Shared Configurations

# PostgreSQL Settings (container name: db)
DB_HOST = "db"
DB_NAME = "triage_db"
DB_USER = "user"
DB_PASS = "password"
DB_PORT = 5432

# Orchestrator timing (seconds)
RUN_INTERVAL_SECS = 10  # For demo; set to 300 for every 5 minutes
STOP_AFTER_CYCLES = 3   # For demo; set to None for indefinite

# News API Configuration (Mocked for Agent 2)
NEWS_TOPIC = "Quantum Computing"

# Sentiment Thresholds (Used by Agent 3)
# Using VADER's compound score in [-1, +1]
HIGH_PRIORITY_THRESHOLD = 0.5  # absolute value; >= +0.5 or <= -0.5 => HIGH PRIORITY

# Service URLs (internal Docker network hostnames)
RETRIEVER_URL = "http://agent2:8000"
ANALYST_URL   = "http://agent3:8001"
