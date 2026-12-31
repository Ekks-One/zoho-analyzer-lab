import sqlite3
from unittest.mock import Mock

import zoho_api
from storage import ticket_repository as repo


def test_collection_refresh(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")
    repo.initialize_database()

    ticket = {
        "id": "1001",
        "ticketNumber": "7996",
        "modifiedTime": "2026-12-29T10:00:00Z"
    }

    repo.save_tickets([ticket])

    # Original collections
    repo.save_time_entries("1001", [
        {"id": "2001", "description": "Printer repair"},
        {"id": "2002", "description": "Old notes"}
    ])

    repo.save_conversations("1001", [
        {"id": "3001", "content": "Old conversation"}
    ])

    # Simulate a modified parent ticket
    ticket["modifiedTime"] = "2026-12-30T10:00:00Z"
    repo.save_tickets([ticket])

    # Simulate updated collections from Zoho
    monkeypatch.setattr(
        zoho_api,
        "get_time_entries",
        Mock(return_value=[
            {"id": "2001", "description": "Updated repair notes"}
        ])
    )

    monkeypatch.setattr(
        zoho_api,
        "get_conversations",
        Mock(return_value=[])
    )

    # Run the normal pending synchronization workflow
    assert zoho_api.sync_pending_time_entries() == 1
    assert zoho_api.sync_pending_conversations() == 0

    connection = sqlite3.connect(repo.DB_PATH)

    try:
        entries = connection.execute("""
            SELECT id, notes FROM time_entries
        """).fetchall()

        conversations = connection.execute("""
            SELECT id FROM conversations
        """).fetchall()
    finally:
        connection.close()

    assert entries == [("2001", "Updated repair notes")]
    assert conversations == []

    assert repo.time_entries_synced("1001")
    assert repo.conversations_synced("1001")