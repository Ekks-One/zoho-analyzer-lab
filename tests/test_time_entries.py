import sqlite3
import zoho_api
import pytest

from storage import ticket_repository as repo
from unittest.mock import Mock


@pytest.fixture
def sample_time_entries():
    return [
        {
            "id": "2001",
            "description": "Reinstalled printer driver",
            "executedTime": "2026-12-29T10:00:00Z"
        },
        {
            "id": "2002",
            "description": "Verified successful printing",
            "executedTime": "2026-12-29T10:30:00Z"
        }
    ]


def test_get_time_entries(monkeypatch, sample_time_entries):
    mock_response = Mock(status_code=200)
    mock_response.json.return_value = {
        "data": sample_time_entries
    }

    mock_get = Mock(return_value=mock_response)

    monkeypatch.setattr(zoho_api.requests, "get", mock_get)
    monkeypatch.setattr(
        zoho_api,
        "get_access_token",
        Mock(return_value="test_token")
    )

    entries = zoho_api.get_time_entries("1001")

    assert entries == sample_time_entries
    mock_get.assert_called_once()


def test_save_time_entries(monkeypatch, tmp_path, sample_time_entries):
        
        monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")

        repo.initialize_database()

        repo.save_tickets([
            {
                "id": "1001",
                "ticketNumber": "7996",
                "subject": "Printer issue",
                "status": "Closed"
            }
        ])

        repo.save_time_entries("1001", sample_time_entries)

        connection = sqlite3.connect(repo.DB_PATH)

        try:
            rows = connection.execute(
                "SELECT * FROM time_entries WHERE ticket_id = ?",
                ("1001",)
            ).fetchall()
        finally:
            connection.close()

        assert len(rows) == 2
        assert all(row[1] == "1001" for row in rows)