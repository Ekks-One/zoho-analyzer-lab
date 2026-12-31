import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "tickets.db"

# ============================================================
# DATABASE SCHEMA
# ============================================================
#
# tickets
# ├── id                       TEXT (Primary Key, NOT NULL)
# ├── ticket_number            TEXT (NOT NULL)
# ├── subject                  TEXT
# ├── description              TEXT
# ├── status                   TEXT
# ├── modified_at              TEXT
# ├── time_entries_synced_at   TEXT
# └── conversations_synced_at  TEXT
#
# conversations
# ├── id                       TEXT (Primary Key, NOT NULL)
# ├── ticket_id                TEXT (Foreign Key, NOT NULL)
# ├── type                     TEXT
# ├── content                  TEXT
# └── visibility               TEXT
#
# time_entries
# ├── id                       TEXT (Primary Key, NOT NULL)
# ├── ticket_id                TEXT (Foreign Key, NOT NULL)
# ├── notes                    TEXT
# └── executed_time            TEXT
#
# ============================================================
# RELATIONSHIPS
# ============================================================
#
# tickets.id (PK)
#     ├── 1:N → conversations.ticket_id (FK)
#     └── 1:N → time_entries.ticket_id (FK)
#
# Each ticket can have zero or multiple conversations
# and time entries.
#
# ============================================================
# INDEXES
# ============================================================
#
# conversations_lookup → conversations(ticket_id)
# time_entry_lookup    → time_entries(ticket_id)
#
# ============================================================
# SYNCHRONIZATION TRACKING
# ============================================================
#
# modified_at:
#     Last modification timestamp reported by Zoho.
#
# time_entries_synced_at:
#     Last successful time entry synchronization.
#
# conversations_synced_at:
#     Last successful conversation listing synchronization.
#
# NULL synchronization timestamps indicate that the
# associated collection requires synchronization.
#
# ============================================================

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

    #Conversations Table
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

    #Time Entries Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS time_entries (
            id TEXT PRIMARY KEY NOT NULL,
            ticket_id TEXT NOT NULL,
            notes TEXT,
            executed_time TEXT,
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        )
    """)

    #Index for better lookup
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

# Check if Ticket exists in database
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

# Save Tickets to database
def save_tickets(tickets):
    connection = sqlite3.connect(DB_PATH)

    # Convert Zoho ticket dictionaries into rows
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
        #Inserts new tickets
        #Backfill missing timestamps
        #Update changed timestamps
        #Skip matching timestamps
        cursor = connection.executemany("""
            INSERT INTO tickets (
                id, ticket_number, subject, description, status, modified_at
            )
            VALUES (?, ?, ?, ?, ?, ?)

            ON CONFLICT(id) DO UPDATE SET
                ticket_number = excluded.ticket_number,
                subject = excluded.subject,
                description = COALESCE(excluded.description, tickets.description),
                status = excluded.status,
                modified_at = excluded.modified_at,

                time_entries_synced_at = CASE
                    WHEN tickets.modified_at IS NOT NULL THEN NULL
                    ELSE tickets.time_entries_synced_at
                END,

                conversations_synced_at = CASE
                    WHEN tickets.modified_at IS NOT NULL THEN NULL
                    ELSE tickets.conversations_synced_at
                END

            WHERE excluded.modified_at IS NOT NULL
                AND tickets.modified_at IS NOT excluded.modified_at
        """, rows) # Only update tickets that are different  
        # Excluded represents incoming duplicate

        connection.commit()
        # Return how many rows affects
        return cursor.rowcount
        
    finally:
        connection.close()
        

# Insert or update time entries for a ticket
def save_time_entries(ticket_id, time_entries, replace=False):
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
        if replace:
            connection.execute("""
                DELETE FROM time_entries
                WHERE ticket_id = ?
            """, (ticket_id,))
        # Batch insert time entry and update exisiting records on ID conflict 
        connection.executemany("""
            INSERT INTO time_entries (
                id, ticket_id, notes, executed_time
            )
            VALUES (?, ?, ?, ?)

            
            ON CONFLICT(id) DO UPDATE SET
                ticket_id = excluded.ticket_id,
                notes = excluded.notes,
                executed_time = excluded.executed_time
        """, rows) #If entry is duplicate, update it

        #Update Sync timestamp 
        connection.execute("""
            UPDATE tickets
            SET time_entries_synced_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (ticket_id,))
        connection.commit()

    finally:
        connection.close()

#Get time entries that still need to be synced
def get_pending_time_entry_tickets():
    connection = sqlite3.connect(DB_PATH)

    try:
        #Fetch all tickets without a synced time
        rows = connection.execute("""
            SELECT id
            FROM tickets
            WHERE time_entries_synced_at IS NULL
        """).fetchall()

        # Extract ticket IDs from the query results
        return [row[0] for row in rows]

    finally:
        connection.close()

# Check whether a ticket's time entries have been synchronized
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

# Insert or update conversations for a ticket
def save_conversations(ticket_id, conversations, replace=False):
    rows = []

    # Conversaton threads may contain summaries instead of full content
    for conversation in conversations:
        content = conversation.get("content")

        if content is None:
            content = conversation.get("summary")

        # Normalize visibility across threads and comments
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
        if replace:
            connection.execute("""
                DELETE FROM conversations
                WHERE ticket_id = ?
            """, (ticket_id,))
            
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

        # Only mark the conversation collection as synchronized after successful storage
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

# def get_ticket_modified_at(ticket_id):
#     connection = sqlite3.connect(DB_PATH)

#     try:
#         row = connection.execute("""
#             SELECT conversations
#             FROM tickets
#             WHERE id = ?
#         """, (ticket_id,)).fetchone()