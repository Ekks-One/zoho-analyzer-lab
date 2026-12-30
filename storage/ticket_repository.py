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

def get_pending_time_entry_tickets():
    connection = sqlite3.connect(DB_PATH)

    try:
        rows = connection.execute("""
            SELECT id
            FROM tickets
            WHERE time_entries_synced_at IS NULL
        """).fetchall()

        return [row[0] for row in rows]

    finally:
        connection.close()

def time_entries_synced(ticket_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        row = connection.execute("""
            SELECT time_entries_synced_at
            FROM tickets
            WHERE id = ?
        """, (ticket_id,)).fetchone()

        if row is None:
            raise ValueError("Ticket does not exist")

        return row[0] is not None

    finally:
        connection.close()

def save_conversations(ticket_id, conversations):
    rows = []

    for conversation in conversations:
        content = conversation.get("content")

        if content is None:
            content = conversation.get("summary")

        visibility = conversation.get("visibility")

        if visibility is None:
            if "isPublic" in conversation:
                visibility = (
                    "public"
                    if conversation["isPublic"]
                    else "private"
                )

        rows.append((
            conversation["id"],
            ticket_id,
            conversation.get("type"),
            content,
            visibility
        ))

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.executemany("""
            INSERT INTO conversations (
                id, ticket_id, type, content, visibility
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(id) DO UPDATE SET
                ticket_id = excluded.ticket_id,
                type = excluded.type,
                content = excluded.content,
                visibility = excluded.visibility
        """, rows)

        connection.execute("""
            UPDATE tickets
            SET conversations_synced_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (ticket_id,))

        connection.commit()

    finally:
        connection.close()

def get_pending_conversation_tickets():
    connection = sqlite3.connect(DB_PATH)

    try:
        rows = connection.execute("""
            SELECT id
            FROM tickets
            WHERE conversations_synced_at IS NULL
        """).fetchall()

        return [row[0] for row in rows]

    finally:
        connection.close()

def conversations_synced(ticket_id):
    connection = sqlite3.connect(DB_PATH)

    try:
        row = connection.execute("""
            SELECT conversations_synced_at
            FROM tickets
            WHERE id = ?
        """, (ticket_id,)).fetchone()

        if row is None:
            raise ValueError("Ticket does not exist")

        return row[0] is not None

    finally:
        connection.close()