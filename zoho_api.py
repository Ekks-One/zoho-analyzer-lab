import requests
import os
from dotenv import load_dotenv
from zoho_auth import get_access_token
from storage.ticket_repository import (
    initialize_database,
    ticket_exists,
    save_tickets,
    save_time_entries,
    get_pending_time_entry_tickets,
    time_entries_synced,
    save_conversations,
    get_pending_conversation_tickets,
    conversations_synced
)

load_dotenv()

ZOHO_ORG_ID = os.getenv("ZOHO_ORG_ID")
ZOHO_DESK_API_URL = os.getenv("ZOHO_DESK_API_URL")

#TICKET METHODS

#Get Tickets from Zoho
def get_tickets(limit=50, status="Closed"):

    headers = {
        "Authorization": f"Zoho-oauthtoken {get_access_token()}",
        "orgId": ZOHO_ORG_ID
    }

    response = requests.get(
        f"{ZOHO_DESK_API_URL}/tickets",
        headers=headers,
        params={"limit": limit, 
                "status": status, 
                "sortBy": "-createdTime"
                },
        timeout=10
    )

    response.raise_for_status()
    data = response.json()

    for ticket in data["data"]:
        print(ticket["ticketNumber"], ticket["id"])
    return data["data"]


def sync_tickets(limit=5):
    initialize_database()

    tickets = get_tickets(limit)

    new_tickets = [
        ticket for ticket in tickets
        if not ticket_exists(ticket["id"])
    ]

    save_tickets(new_tickets)

    return len(new_tickets)


def get_time_entries(ticket_id):
    headers = {
        "Authorization": f"Zoho-oauthtoken {get_access_token()}",
        "orgId": ZOHO_ORG_ID
    }

    entries = []
    offset = 0
    limit = 100

    while True:
        response = requests.get(
            f"{ZOHO_DESK_API_URL}/tickets/{ticket_id}/timeEntry",
            headers=headers,
            params={
                "from": offset,
                "limit": limit
            },
            timeout=10
        )

        response.raise_for_status()

        print(
            "Credits used:",
            response.headers.get("X-Rate-Limit-Request-Weight-v3")
        )

        #No content available 
        if response.status_code == 204:
            break

        #Get time entries
        batch = response.json()["data"]

        #Add them to the list
        entries.extend(batch)

        # Stop when the final page contains fewer than 100 entries
        if len(batch) < limit:
            break

        
        offset += len(batch)

    return entries

def sync_time_entries(ticket_id, force=False):
    initialize_database()

    if time_entries_synced(ticket_id) and not force:
        return 0

    time_entries = get_time_entries(ticket_id)

    save_time_entries(ticket_id, time_entries)

    return len(time_entries)

def sync_pending_time_entries():
    initialize_database()

    pending_tickets = get_pending_time_entry_tickets()

    total_entries = 0

    for ticket_id in pending_tickets:
        total_entries += sync_time_entries(ticket_id)

    return total_entries

def get_conversations(ticket_id):
    headers = {
        "Authorization": f"Zoho-oauthtoken {get_access_token()}",
        "orgId": ZOHO_ORG_ID
    }

    conversations = []
    offset = 0
    limit = 100

    while True:
        response = requests.get(
            f"{ZOHO_DESK_API_URL}/tickets/{ticket_id}/conversations",
            headers=headers,
            params={
                "from": offset,
                "limit": limit
            },
            timeout=10
        )

        response.raise_for_status()

        print(
            "Conversation credits used:",
            response.headers.get("X-Rate-Limit-Request-Weight-v3")
        )

        if response.status_code == 204:
            break

        batch = response.json()["data"]
        conversations.extend(batch)

        if len(batch) < limit:
            break

        offset += len(batch)

    return conversations

def sync_conversations(ticket_id, force=False):
    initialize_database()

    if conversations_synced(ticket_id) and not force:
        return 0

    conversations = get_conversations(ticket_id)

    save_conversations(ticket_id, conversations)

    return len(conversations)

def sync_pending_conversations():
    initialize_database()

    pending_tickets = get_pending_conversation_tickets()

    total_conversations = 0

    for ticket_id in pending_tickets:
        total_conversations += sync_conversations(ticket_id)

    return total_conversations

if __name__ == "__main__":
    saved_tickets = sync_tickets(limit=5)
    print(f"Saved {saved_tickets} new tickets")

    saved_entries = sync_pending_time_entries()
    print(f"Synchronized {saved_entries} time entries")

    saved_conversations = sync_pending_conversations()
    print(f"Synchronized {saved_conversations} conversations")