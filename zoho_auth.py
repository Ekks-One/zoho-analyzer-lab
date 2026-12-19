import requests
import os
from dotenv import load_dotenv, set_key
load_dotenv()
ZOHO_CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
ZOHO_ACCOUNTS_URL = os.getenv("ZOHO_ACCOUNTS_URL")
ZOHO_CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
ZOHO_AUTH_CODE = os.getenv("ZOHO_AUTH_CODE")
ZOHO_REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")

def exchange_auth_code():
    response = requests.post(f"{ZOHO_ACCOUNTS_URL}/oauth/v2/token",
        data ={
            "client_id": ZOHO_CLIENT_ID,
            "client_secret": ZOHO_CLIENT_SECRET,
            "grant_type": "authorization_code",
            "code": ZOHO_AUTH_CODE
        },
        timeout=10
    )
    response.raise_for_status()
    data = response.json() # Parses JSON response into a Python dict
    if not data.get("access_token") or not data.get("refresh_token"):
        raise ValueError(
            f"Authentication failed: {data.get('error', 'Missing tokens')}"
        )       
    ## Returns 
    #   access_token: An authorized key that can be used by your application to access the required resource (mentioned in the scope). Validity: 1 hour.
    #   refresh_token: A special token that can be used by your application to refresh the access token once it is expired. This token won't expire.
    #   api_domain: The domain the app needs to make service API requests to.
    #   token_type: Indicates the type of access token that is generated. The token type that is used in Zoho's OAuth implementation is Bearer.
    #   expires_in: Indicates the time (in seconds) in which the access token will expire.
    
    return data

def refresh_access_token():
    response = requests.post(f"{ZOHO_ACCOUNTS_URL}/oauth/v2/token",
            data ={
                "client_id": ZOHO_CLIENT_ID,
                "client_secret": ZOHO_CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": ZOHO_REFRESH_TOKEN 
            },
            timeout=10
        )
    response.raise_for_status()
    data = response.json() # Parses JSON response into a Python dict
    if not data.get("access_token") or not data.get("refresh_token"):
        raise ValueError(
            f"Authentication failed: {data.get('error', 'Missing tokens')}"
        )       
    ## Returns 
    #   access_token: An authorized key that can be used by your application to access the required resource (mentioned in the scope). Validity: 1 hour.
    #   refresh_token: A special token that can be used by your application to refresh the access token once it is expired. This token won't expire.
    #   api_domain: The domain the app needs to make service API requests to.
    #   token_type: Indicates the type of access token that is generated. The token type that is used in Zoho's OAuth implementation is Bearer.
    #   expires_in: Indicates the time (in seconds) in which the access token will expire.
    
    return data
if __name__ == "__main__":
    data = exchange_auth_code()

    set_key(".env", "ZOHO_REFRESH_TOKEN", data["refresh_token"])

    print("Authentication successful")
    print("Refresh token saved to .env")