import zoho_api
import pytest
from storage import ticket_repository as repo
from unittest.mock import Mock

@pytest.fixture
def sample_tickets():
    return [
        {
            "id": "1001",
            "ticketNumber": "7996",
            "subject": "Printer issue",
            "description": "Unable to print",
            "status": "Closed"
        },
        {
            "id": "1002",
            "ticketNumber": "7997",
            "subject": "No Issue",
            "description": "No problem at all",
            "status": "Closed"
        },
        {
            "id": "1003",
            "ticketNumber": "7998",
            "subject": "Spotify Music Sucks",
            "description": "Current spotify music sucks",
            "status": "Closed"
        },
        {
            "id": "1004",
            "ticketNumber": "7999",
            "subject": "Fridge won't open",
            "description": "Fridge is stuck in loading",
            "status": "Closed"
        },
        {
            "id": "1005",
            "ticketNumber": "8000",
            "subject": "Cussing In Work",
            "description": "Co-worker has cussed and need to patch him",
            "status": "Closed"
        }
    ]

def test_sync_tickets(monkeypatch, tmp_path, sample_tickets):
    monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")

    mock_get_tickets = Mock(return_value=sample_tickets)
    
    monkeypatch.setattr(
        zoho_api, "get_tickets", mock_get_tickets
    )

    saved_count = zoho_api.sync_tickets(limit=5)

    assert saved_count == 5

    for ticket in sample_tickets:
        assert repo.ticket_exists(ticket["id"])

    mock_get_tickets.assert_called_once()


def test_sync_existing_tickets(monkeypatch, tmp_path, sample_tickets):
    monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")
    mock_get_tickets = Mock(return_value=sample_tickets)
        
    monkeypatch.setattr(
        zoho_api, "get_tickets", mock_get_tickets
    )
    first_saved_count = zoho_api.sync_tickets(limit=5)
    assert first_saved_count == 5
    second_saved_count = zoho_api.sync_tickets(limit=5)
    assert second_saved_count == 0