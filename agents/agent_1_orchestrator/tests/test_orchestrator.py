
from unittest.mock import patch, MagicMock
from datetime import datetime, timezone

# Import functions from orchestrator
import agents.agent_1_orchestrator.main as orch

def test_insert_result_executes_sql():
    fake_conn = MagicMock()
    fake_cursor = MagicMock()
    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor

    run_ts = datetime.now(timezone.utc)
    orch.insert_result(
        fake_conn, run_ts, "req-123", "Quantum Computing",
        "Test Title", "https://example.com", 0.75, "HIGH PRIORITY"
    )

    fake_cursor.execute.assert_called_once()
    args, kwargs = fake_cursor.execute.call_args
    # Verify SQL structure and parameters length
    assert "INSERT INTO triage_results" in args[0]
    assert len(args[1]) == 7
    assert args[1][2] == "Quantum Computing"
    assert args[1][3] == "Test Title"

@patch("agents.agent_1_orchestrator.main.requests.get")
@patch("agents.agent_1_orchestrator.main.requests.post")
def test_fetch_and_analyze_flow(mock_post, mock_get):
    # Mock Agent 2 response
    mock_get.return_value = MagicMock(status_code=200, json=lambda: {
        "topic": "Quantum Computing",
        "title": "Quantum breakthrough promises faster optimization",
        "content": "Improved efficiency and strong reliability with success.",
        "url": "https://example.com/quantum"
    })

    # Mock Agent 3 response
    mock_post.return_value = MagicMock(status_code=200, json=lambda: {
        "score": 0.65, "category": "HIGH PRIORITY"
    })

    art = orch.fetch_article("Quantum Computing")
    assert art["title"].startswith("Quantum")
    assert "content" in art

    analysis = orch.analyze_content(art["content"])
    assert analysis["category"] == "HIGH PRIORITY"

@patch("agents.agent_1_orchestrator.main.psycopg2.connect")
def test_connect_db_creates_schema(mock_connect):
    fake_conn = MagicMock()
    fake_cursor = MagicMock()
    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor
    mock_connect.return_value = fake_conn

    conn = orch.connect_db()
    assert conn == fake_conn
    # Ensure CREATE TABLE and INDEX statements were executed
    assert fake_cursor.execute.call_count >= 3
    executed_sql = [call_args[0][0] for call_args in fake_cursor.execute.call_args_list]
    assert any("CREATE TABLE IF NOT EXISTS triage_results" in s for s in executed_sql)
    assert any("CREATE INDEX IF NOT EXISTS idx_triage_by_category" in s for s in executed_sql)
