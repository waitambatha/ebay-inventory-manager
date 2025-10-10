# token_utils.py
import os, json, time, base64, requests
from pathlib import Path
from dotenv import load_dotenv
import os
import json

# Load environment variables
load_dotenv()

CONFIG_PATH = Path("config.json")

# Default scopes: adjust to match what you originally requested during consent.
DEFAULT_SCOPES = (
    "https://api.ebay.com/oauth/api_scope/sell.inventory "
    "https://api.ebay.com/oauth/api_scope/sell.account"
).strip()

ENDPOINTS = {
    "sandbox": "https://api.sandbox.ebay.com/identity/v1/oauth2/token",
    "production": "https://api.ebay.com/identity/v1/oauth2/token",
}

def _load_config(path: Path = CONFIG_PATH) -> dict:
    if not path.exists():
        # Create a minimal file to start with
        cfg = {"access_token": "", "expires_at": 0}
        path.write_text(json.dumps(cfg, indent=2))
        return cfg

    try:
        content = path.read_text().strip()
        if not content:
            # File exists but is empty
            cfg = {"access_token": "", "expires_at": 0}
            path.write_text(json.dumps(cfg, indent=2))
            return cfg
        return json.loads(content)
    except json.JSONDecodeError:
        # File exists but contains invalid JSON
        cfg = {"access_token": "", "expires_at": 0}
        path.write_text(json.dumps(cfg, indent=2))
        return cfg

def _save_config(cfg: dict, path: Path = CONFIG_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2))
    tmp.replace(path)

def _is_expired(expires_at: int, skew: int = 60) -> bool:
    """Return True if token is expired or about to expire within `skew` seconds."""
    return int(time.time()) >= int(expires_at or 0) - skew

def _refresh_access_token(*, env: str, scopes: str) -> tuple[str, int]:
    """
    Use refresh_token grant to mint a new access token.
    Returns (access_token, new_expires_at_epoch).
    """
    client_id = os.environ["EBAY_CLIENT_ID"]
    client_secret = os.environ["EBAY_CLIENT_SECRET"]
    refresh_token = os.environ["EBAY_REFRESH_TOKEN"]
    token_url = ENDPOINTS.get(env, ENDPOINTS["sandbox"])

    basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    headers = {
        "Authorization": f"Basic {basic}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
        "scope": scopes,
    }
    resp = requests.post(token_url, headers=headers, data=data, timeout=30)
    if resp.status_code >= 400:
        raise RuntimeError(f"Refresh failed [{resp.status_code}]: {resp.text}")

    payload = resp.json()
    access_token = payload["access_token"]
    expires_in = int(payload.get("expires_in", 7200))
    expires_at = int(time.time()) + expires_in
    return access_token, expires_at

def get_headers(config_path: str | Path = CONFIG_PATH, *, skew: int = 60) -> dict:
    """
    Returns HEADERS suitable for eBay Sell API calls.
    - Checks if the stored access token is expired (with skew).
    - If expired/missing, refreshes using .env creds and updates config.json.
    """
    env = (os.getenv("EBAY_ENV") or "sandbox").strip().lower()
    scopes = (os.getenv("EBAY_SCOPES") or DEFAULT_SCOPES).strip()

    cfg = _load_config(Path(config_path))

    if not cfg.get("access_token") or _is_expired(cfg.get("expires_at", 0), skew=skew):
        new_token, new_expiry = _refresh_access_token(env=env, scopes=scopes)
        cfg["access_token"] = new_token
        cfg["expires_at"] = new_expiry
        _save_config(cfg, Path(config_path))

    access_token = cfg["access_token"]
    return {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
        "Content-Language": "en-US"
    }
