import sqlite3
import pytest

from storage import ticket_repository as repo


@pytest.fixture
def sample_ticket(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")
    repo.initialize_database()

    return {
        "id": "1001",
        "ticketNumber": "7996",
        "subject": "Printer issue",
        "description": "Unable to print",
        "status": "Closed",
        "modifiedTime": "2026-12-29T10:00:00Z"
    }


def test_unchanged_ticket(sample_ticket):
    repo.save_tickets([sample_ticket])
    repo.save_time_entries("1001", [])
    repo.save_conversations("1001", [])

    assert repo.save_tickets([sample_ticket]) == 0

    assert repo.time_entries_synced("1001")
    assert repo.conversations_synced("1001")


def test_modified_ticket(sample_ticket):
    repo.save_tickets([sample_ticket])
    repo.save_time_entries("1001", [])
    repo.save_conversations("1001", [])

    modified_ticket = {
        **sample_ticket,
        "subject": "Printer issue resolved",
        "modifiedTime": "2026-12-30T10:00:00Z"
    }

    assert repo.save_tickets([modified_ticket]) == 1

    assert not repo.time_entries_synced("1001")
    assert not repo.conversations_synced("1001")

    connection = sqlite3.connect(repo.DB_PATH)

    try:
        row = connection.execute("""
            SELECT subject, modified_at
            FROM tickets
            WHERE id = ?
        """, ("1001",)).fetchone()
    finally:
        connection.close()

    assert row == (
        "Printer issue resolved",
        "2026-12-30T10:00:00Z"
    )


def test_backfill_modified_time(sample_ticket):
    old_ticket = {
        **sample_ticket,
        "modifiedTime": None
    }

    repo.save_tickets([old_ticket])
    repo.save_time_entries("1001", [])
    repo.save_conversations("1001", [])

    assert repo.save_tickets([sample_ticket]) == 1

    assert repo.time_entries_synced("1001")
    assert repo.conversations_synced("1001")


def test_missing_remote_modified_time(sample_ticket):
    repo.save_tickets([sample_ticket])
    repo.save_time_entries("1001", [])
    repo.save_conversations("1001", [])

    incoming_ticket = {
        **sample_ticket,
        "modifiedTime": None
    }

    assert repo.save_tickets([incoming_ticket]) == 0

    assert repo.time_entries_synced("1001")
    assert repo.conversations_synced("1001")