import sqlite3
import zoho_api
import pytest

from storage import ticket_repository as repo
from unittest.mock import Mock
from requests.exceptions import HTTPError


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

@pytest.fixture
def stored_ticket(monkeypatch, tmp_path):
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

    return "1001"


@pytest.fixture
def mock_http(monkeypatch):
    mock_get = Mock()

    monkeypatch.setattr(zoho_api.requests, "get", mock_get)
    monkeypatch.setattr(
        zoho_api, "get_access_token",
        Mock(return_value="test_token")
    )

    return mock_get


def make_response(data=None, status_code=200):
    response = Mock(status_code=status_code)
    response.json.return_value = {"data": data}
    response.headers = {
        "X-Rate-Limit-Request-Weight-v3": "3"
    }

    return response


def read_database(query, params=()):
    connection = sqlite3.connect(repo.DB_PATH)

    try:
        return connection.execute(query, params).fetchall()
    finally:
        connection.close()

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


def test_time_entries_pagination(mock_http, sample_time_entries):
    first_page = [
        {"id": str(i)}
        for i in range(100)
    ]

    second_page = sample_time_entries

    mock_http.side_effect = [
        make_response(first_page),
        make_response(second_page)
    ]

    entries = zoho_api.get_time_entries("1001")

    assert entries == first_page + second_page
    assert len(entries) == 102
    assert mock_http.call_count == 2

    offsets = [
        call.kwargs["params"]["from"]
        for call in mock_http.call_args_list
    ]

    assert offsets == [0, 100]

@pytest.mark.parametrize("status_code", [200, 204])
def test_empty_time_entries(mock_http, status_code):
    response = make_response([], status_code)
    mock_http.return_value = response

    entries = zoho_api.get_time_entries("1001")

    assert entries == []
    mock_http.assert_called_once()

    if status_code == 204:
        response.json.assert_not_called()

def test_duplicate_time_entries(stored_ticket, sample_time_entries):
    repo.save_time_entries(
        stored_ticket, sample_time_entries
    )

    updated_entries = [
        {
            "id": "2001",
            "description": "Updated printer repair notes",
            "executedTime": "2026-12-29T10:00:00Z"
        }
    ]

    repo.save_time_entries(
        stored_ticket, updated_entries
    )

    rows = read_database("""
        SELECT id, notes
        FROM time_entries
        WHERE ticket_id = ?
        ORDER BY id
    """, (stored_ticket,))

    assert len(rows) == 2
    assert rows[0] == ("2001", "Updated printer repair notes")

def test_sync_time_entries_timestamp(monkeypatch, stored_ticket, sample_time_entries):
    mock_get = Mock(return_value=sample_time_entries)

    monkeypatch.setattr(
        zoho_api, "get_time_entries", mock_get
    )

    saved_count = zoho_api.sync_time_entries(stored_ticket)

    timestamp = read_database("""
        SELECT time_entries_synced_at
        FROM tickets
        WHERE id = ?
    """, (stored_ticket,))[0][0]

    assert saved_count == 2
    assert timestamp is not None

    mock_get.assert_called_once_with(stored_ticket)

def test_sync_unknown_ticket(monkeypatch, stored_ticket):
    mock_get = Mock()

    monkeypatch.setattr(
        zoho_api, "get_time_entries", mock_get
    )

    with pytest.raises(ValueError):
        zoho_api.sync_time_entries("9999")

    mock_get.assert_not_called()

def test_failed_sync_does_not_update_timestamp(mock_http, stored_ticket):
    first_page = [
        {"id": str(i)}
        for i in range(100)
    ]

    failed_response = make_response(
        status_code=500
    )

    failed_response.raise_for_status.side_effect = (
        HTTPError("Server error")
    )

    mock_http.side_effect = [
        make_response(first_page),
        failed_response
    ]

    with pytest.raises(HTTPError):
        zoho_api.sync_time_entries(stored_ticket)

    timestamp = read_database("""
        SELECT time_entries_synced_at
        FROM tickets
        WHERE id = ?
    """, (stored_ticket,))[0][0]

    entries = read_database("""
        SELECT id FROM time_entries
        WHERE ticket_id = ?
    """, (stored_ticket,))

    assert timestamp is None
    assert entries == []
    assert mock_http.call_count == 2

def test_sync_empty_time_entries(monkeypatch, stored_ticket):
    mock_get = Mock(return_value=[])

    monkeypatch.setattr(
        zoho_api, "get_time_entries", mock_get
    )

    saved_count = zoho_api.sync_time_entries(stored_ticket)

    timestamp = read_database("""
        SELECT time_entries_synced_at
        FROM tickets
        WHERE id = ?
    """, (stored_ticket,))[0][0]

    assert saved_count == 0
    assert timestamp is not None

def test_skip_synced_time_entries(monkeypatch, stored_ticket, sample_time_entries):
    repo.save_time_entries(
        stored_ticket, sample_time_entries
    )

    mock_get = Mock(return_value=sample_time_entries)

    monkeypatch.setattr(
        zoho_api, "get_time_entries", mock_get
    )

    saved_count = zoho_api.sync_time_entries(stored_ticket)

    assert saved_count == 0
    mock_get.assert_not_called()

