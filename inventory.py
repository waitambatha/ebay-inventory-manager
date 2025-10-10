# inventory_script.py
from token_manager import EbayTokenManager
import requests

mgr = EbayTokenManager(config_path="config.json", env="sandbox")
access_token = mgr.get_access_token()  # auto-refreshes if needed

headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json",
    "Accept": "application/json",
}

# Example: call an inventory endpoint (replace with your real call)
r = requests.get(
    "https://api.sandbox.ebay.com/sell/inventory/v1/location",
    headers=headers,
    timeout=30
)
r.raise_for_status()
print(r.json())
