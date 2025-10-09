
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


def get_inventory_items(limit=25, offset=0):
    """
    Retrieve a list of inventory items.
    :param limit: Number of items to return (default: 25)
    :param offset: Starting index for pagination (default: 0)
    :return: Response status and list of items
    """
    url = f"{BASE_URL}/inventory_item"
    params = {"limit": str(limit), "offset": str(offset)}
    try:
        response = requests.get(url, headers=HEADERS, params=params)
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
    # Example parameters
    limit = 10
    offset = 0

    # Make the API call
    result = get_inventory_items(limit, offset)
    print(json.dumps(result, indent=2))