from token_utils import get_headers
import requests
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# eBay API configuration
BASE_URL = "https://api.sandbox.ebay.com/sell/inventory/v1"
USER_TOKEN = os.getenv("EBAY_USER_TOKEN")

# HEADERS = {
#     "Authorization": f"Bearer {USER_TOKEN}",
#     "Content-Type": "application/json",
#     "Content-Language": "en-US"
# }

HEADERS = get_headers("config.json") 

def create_or_replace_inventory_item(sku, payload):
    """
    Create or replace an inventory item with the given SKU.
    :param sku: Unique seller-defined SKU (string)
    :param payload: Dictionary containing inventory item details
    :return: Response status and message
    """
    url = f"{BASE_URL}/inventory_item/{sku}"
    try:
        response = requests.put(url, headers=HEADERS, json=payload)
        response.raise_for_status()
        return {"status": "success", "status_code": response.status_code,
                "message": "Inventory item created or updated"}
    except requests.RequestException as e:
        return {
            "status": "error",
            "status_code": response.status_code if response else None,
            "message": str(e),
            "error_details": response.json() if response and response.content else None
        }


if __name__ == "__main__":
    # Prompt user for SKU
    sku = input("Enter SKU: ").strip()
    if not sku:
        print(json.dumps({"status": "error", "message": "SKU cannot be empty"}, indent=2))
        exit(1)

    # Example payload for creating an inventory item
    sample_payload = {
        "availability": {
            "shipToLocationAvailability": {
                "quantity": 10
            }
        },
        "condition": "NEW",
        "product": {
            "title": "Test Widget",
            "description": "A brand new test widget",
            "imageUrls": ["https://example.com/widget.jpg"],
            "upc": ["123456789012"]
        }
    }

    # Make the API call
    result = create_or_replace_inventory_item(sku, sample_payload)
    print(json.dumps(result, indent=2))

