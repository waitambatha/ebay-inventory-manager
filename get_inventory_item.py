
import requests
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

# eBay API configuration
BASE_URL = "https://api.sandbox.ebay.com/sell/inventory/v1"
USER_TOKEN = os.getenv("EBAY_USER_TOKEN")
HEADERS = {
    "Authorization": f"Bearer {USER_TOKEN}",
    "Accept": "application/json"
}


def get_inventory_item(sku):
    """
    Retrieve details of an inventory item by SKU.
    :param sku: Unique seller-defined SKU (string)
    :return: Response status and item details
    """
    url = f"{BASE_URL}/inventory_item/{sku}"
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return {
            "status": "success",
            "status_code": response.status_code,
            "data": response.json()
        }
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

    # Make the API call
    result = get_inventory_item(sku)
    print(json.dumps(result, indent=2))