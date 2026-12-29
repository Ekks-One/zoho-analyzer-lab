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
            status TEXT,
            modified_at TEXT,
            time_entries_synced_at TEXT,
            conversations_synced_at TEXT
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

    #Index for converstations
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS conversations_lookup
        ON conversations(ticket_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS time_entry_lookup
        ON time_entries(ticket_id)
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

    rows = [
        (
            ticket["id"],
            ticket["ticketNumber"],
            ticket.get("subject"),
            ticket.get("description"),
            ticket.get("status"),
            ticket.get("modifiedTime")
        )
        for ticket in tickets
    ]

    try:
        connection.executemany("""
            INSERT INTO tickets (
                id, ticket_number, subject,
                description, status, modified_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, rows)

        connection.commit()

    finally:
        connection.close()

def save_time_entries(ticket_id, time_entries):
    rows = [
        (
            entry["id"],
            ticket_id,
            entry.get("description"),
            entry.get("executedTime")
        )
        for entry in time_entries
    ]

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        #Insert time entry into database, if already exists update in table
        connection.executemany("""
            INSERT INTO time_entries (
                id, ticket_id, notes, executed_time
            )
            VALUES (?, ?, ?, ?)

            
            ON CONFLICT(id) DO UPDATE SET
                ticket_id = excluded.ticket_id,
                notes = excluded.notes,
                executed_time = excluded.executed_time
        """, rows)

        #Update Sync timestamp
        connection.execute("""
            UPDATE tickets
            SET time_entries_synced_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (ticket_id,))
        connection.commit()

    finally:
        connection.close()