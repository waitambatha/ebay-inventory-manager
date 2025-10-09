import urllib.parse
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

client_id = os.getenv("EBAY_CLIENT_ID")
ru_name = os.getenv("EBAY_REDIRECT_URI")
scopes = "https://api.ebay.com/oauth/api_scope/sell.inventory https://api.ebay.com/oauth/api_scope/sell.account"

params = {
    "client_id": client_id,
    "redirect_uri": ru_name,
    "response_type": "code",
    "scope": scopes,
    "state": "my_random_state"
}
auth_url = "https://auth.sandbox.ebay.com/oauth2/authorize?" + urllib.parse.urlencode(params)
print("Go to this URL, grant access:", auth_url)
