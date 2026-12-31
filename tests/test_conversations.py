import sqlite3
from unittest.mock import Mock

import zoho_api
from storage import ticket_repository as repo


def test_sync_nonempty_conversations(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")

    repo.initialize_database()
    repo.save_tickets([
        {
            "id": "1001",
            "ticketNumber": "7996"
        }
    ])

    conversations = [
        {
            "id": "3001",
            "type": "thread",
            "content": "Printer is working after driver reinstall.",
            "visibility": "public"
        },
        {
            "id": "3002",
            "type": "comment",
            "summary": "Verified connectivity and test page.",
            "isPublic": False
        }
    ]

    mock_response = Mock(status_code=200, headers={})
    mock_response.json.return_value = {
        "data": conversations
    }

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(zoho_api.requests, "get", mock_get)
    monkeypatch.setattr(
        zoho_api,
        "get_access_token",
        Mock(return_value="test_token")
    )

    assert zoho_api.sync_conversations("1001") == 2
    assert repo.conversations_synced("1001")

    connection = sqlite3.connect(repo.DB_PATH)

    try:
        rows = connection.execute("""
            SELECT id, ticket_id, type, content, visibility
            FROM conversations
            ORDER BY id
        """).fetchall()
    finally:
        connection.close()

    assert rows == [
        ("3001", "1001", "thread",
         conversations[0]["content"], "public"),
        ("3002", "1001", "comment",
         conversations[1]["summary"], "private")
    ]

    assert zoho_api.sync_conversations("1001") == 0
    mock_get.assert_called_once()