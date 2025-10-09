import os
from dotenv import load_dotenv
from urllib.parse import urlencode

load_dotenv()

client_id = os.getenv("EBAY_CLIENT_ID")
redirect_uri = os.getenv("EBAY_REDIRECT_URI")

# eBay OAuth authorization URL (sandbox)
auth_url = "https://auth.sandbox.ebay.com/oauth2/authorize"

# Scopes - adjust based on what you need
scopes = [
    "https://api.ebay.com/oauth/api_scope/sell.inventory",
    "https://api.ebay.com/oauth/api_scope/sell.inventory.readonly",
]

params = {
    "client_id": client_id,
    "redirect_uri": redirect_uri,
    "response_type": "code",
    "scope": " ".join(scopes)
}

authorization_url = f"{auth_url}?{urlencode(params)}"

print("=" * 70)
print("STEP 1: Visit this URL in your browser:")
print("=" * 70)
print(authorization_url)
print()
print("=" * 70)
print("STEP 2: After authorizing, you'll be redirected to:")
print(f"  {redirect_uri}?code=XXXXX")
print()
print("STEP 3: Copy the 'code' parameter from the URL and update your .env:")
print("  EBAY_CODE=v^1.1....")
print("=" * 70)
print()
print("STEP 4: Run ebay_token.py within 5 minutes to exchange the code")
