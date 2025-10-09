import base64
import requests
import os
from dotenv import load_dotenv

load_dotenv()

client_id = os.getenv("EBAY_CLIENT_ID")
redirect_uri = os.getenv("EBAY_REDIRECT_URI")
client_secret = os.getenv("EBAY_CLIENT_SECRET")
code = os.getenv("EBAY_CODE")

token_url = "https://api.sandbox.ebay.com/identity/v1/oauth2/token"

basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
headers = {
    "Authorization": f"Basic {basic}",
    "Content-Type": "application/x-www-form-urlencoded"
}
data = {
    "grant_type": "authorization_code",
    "code": code,
    "redirect_uri": redirect_uri
}

print("Requesting access token...")
print("Headers:", headers)
print("Data:", data)

resp = requests.post(token_url, headers=headers, data=data)
if resp.status_code != 200:
    print(f"Error {resp.status_code}: {resp.text}")
resp.raise_for_status()
tokens = resp.json()
access_token = tokens["access_token"]
refresh_token = tokens["refresh_token"]
print("Access token:", access_token)
print("Refresh token:", refresh_token)
