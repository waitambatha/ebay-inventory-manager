import requests
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# eBay API configuration
BASE_URL = "https://api.sandbox.ebay.com/sell/inventory/v1"
USER_TOKEN = os.getenv("EBAY_USER_TOKEN")

# --- CONFIGURATION ---
SKU = "345-SK"  # Replace with your actual SKU

# --- API CALL ---
url = f"https://api.sandbox.ebay.com/sell/inventory/v1/offer?sku={SKU}"
headers = {
    "Authorization": f"Bearer {USER_TOKEN}",
    "Content-Type": "application/json",
}

response = requests.get(url, headers=headers)

# --- HANDLE RESPONSE ---
if response.status_code == 200:
    data = response.json()
    print("✅ Successfully retrieved offer(s).")
    for offer in data.get("offers", []):
        print(f"Offer ID: {offer.get('offerId')}")
        if offer.get("listing"):
            print(f"Listing ID: {offer['listing'].get('listingId')}")
            print(f"Listing Status: {offer['listing'].get('listingStatus')}")
        else:
            print("This offer is not yet published.")
else:
    print(f"❌ Error {response.status_code}: {response.text}")
