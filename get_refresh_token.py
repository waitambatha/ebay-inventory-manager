import base64
import requests
import os
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
CLIENT_ID = os.getenv("EBAY_CLIENT_ID")
CLIENT_SECRET = os.getenv("EBAY_CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("EBAY_REFRESH_TOKEN")

# Use sandbox or production depending on your environment
TOKEN_URL = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"

# Scopes must match what you initially requested during authorization
SCOPES = (
    "https://api.ebay.com/oauth/api_scope/sell.inventory "
    "https://api.ebay.com/oauth/api_scope/sell.account"
)

# --- BUILD REQUEST ---
auth_header = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()

headers = {
    "Authorization": f"Basic {auth_header}",
    "Content-Type": "application/x-www-form-urlencoded"
}

data = {
    "grant_type": "refresh_token",
    "refresh_token": REFRESH_TOKEN,
    "scope": SCOPES
}

# --- SEND REQUEST ---
response = requests.post(TOKEN_URL, headers=headers, data=data)
if response.status_code != 200:
    print(f"Error {response.status_code}: {response.text}")
response.raise_for_status()
token_data = response.json()

# --- EXTRACT TOKENS ---
new_access_token = token_data["access_token"]
expires_in = token_data.get("expires_in")
print("✅ New Access Token:", new_access_token)
print(f"⏱️  Expires in: {expires_in} seconds")
