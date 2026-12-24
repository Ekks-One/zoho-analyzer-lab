import requests
import os
from dotenv import load_dotenv
from zoho_auth import get_access_token

load_dotenv()

ZOHO_ORG_ID = os.getenv("ZOHO_ORG_ID")
ZOHO_DESK_API_URL = os.getenv("ZOHO_DESK_API_URL")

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
    return data

def save_tickets(tickets):
    
    return


tickets = get_tickets(5)
save_tickets(tickets)