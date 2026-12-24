import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "tickets.db"


def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY NOT NULL,
            ticket_number TEXT NOT NULL,
            subject TEXT,
            description TEXT,
            status TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY NOT NULL,
            ticket_id TEXT NOT NULL,
            type TEXT,
            content TEXT,
            visibility TEXT,
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS time_entries (
            id TEXT PRIMARY KEY NOT NULL,
            ticket_id TEXT NOT NULL,
            notes TEXT,
            executed_time TEXT,
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        )
    """)

    connection.commit()
    connection.close()

def ticket_exists(ticket_id):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    #Checks if ticket_id exists within the database
    cursor.execute(
        "SELECT 1 FROM tickets WHERE id = ?",
        (ticket_id,)
    )

    exists = cursor.fetchone() is not None

    connection.close()
    return exists

def save_tickets(tickets):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    # Convert ticket dictionaries into tuples
    rows = [
        (
            ticket["id"],
            ticket["ticketNumber"],
            ticket.get("subject"),
            ticket.get("description"),
            ticket.get("status")
        )
        for ticket in tickets
    ]
    
    # Insert rows into the database
    cursor.executemany("""
        INSERT INTO tickets (
            id, ticket_number, subject, description, status
        )
        VALUES (?, ?, ?, ?, ?)
    """, rows)

    connection.commit()
    connection.close()

if __name__ == "__main__":
    print("hi")