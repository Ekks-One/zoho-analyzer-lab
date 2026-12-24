from storage import ticket_repository as repo


def test_save_tickets(monkeypatch, tmp_path):
    monkeypatch.setattr(repo, "DB_PATH", tmp_path / "test.db")

    repo.initialize_database()

    tickets = [
        {
            "id": "1001",
            "ticketNumber": "8083",
            "subject": "Printer issue",
            "description": "Unable to print",
            "status": "Closed"
        }
    ]

    assert not repo.ticket_exists("1001")

    repo.save_tickets(tickets)

    assert repo.ticket_exists("1001")