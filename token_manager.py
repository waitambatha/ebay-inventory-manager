import base64
import json
import os
import time
from pathlib import Path

import requests

SCOPES = (
    "https://api.ebay.com/oauth/api_scope/sell.inventory "
    "https://api.ebay.com/oauth/api_scope/sell.account"
).strip()

ENDPOINTS = {
    "sandbox":    "https://api.sandbox.ebay.com/identity/v1/oauth2/token",
    "production": "https://api.ebay.com/identity/v1/oauth2/token",
}

class EbayTokenManager:
    def __init__(self, config_path="config.json", env="sandbox", skew=60):
        """
        env: 'sandbox' or 'production'
        skew: seconds to refresh early (avoid using a token that expires during a call)
        """
        self.config_path = Path(config_path)
        self.env = env
        self.skew = skew
        self._cfg = self._load()

    # --------- public API ---------
    def get_access_token(self) -> str:
        """
        Returns a valid access token.
        If expired or missing, refreshes and updates the config file.
        """
        env_cfg = self._cfg[self.env]
        now = int(time.time())
        if not env_cfg.get("access_token") or now >= int(env_cfg.get("expires_at", 0)) - self.skew:
            self._refresh_access_token()
        return self._cfg[self.env]["access_token"]

    def force_refresh(self) -> str:
        """Always refresh using the stored refresh token."""
        self._refresh_access_token()
        return self._cfg[self.env]["access_token"]

    # --------- internals ---------
    def _load(self) -> dict:
        if not self.config_path.exists():
            raise FileNotFoundError(f"Missing config at {self.config_path}")
        with self.config_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        # basic validation
        for key in ("client_id", "client_secret", "refresh_token"):
            if key not in data.get(self.env, {}):
                raise ValueError(f"Config for '{self.env}' missing required key: {key}")
        return data

    def _save(self) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.config_path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(self._cfg, f, indent=2)
        tmp.replace(self.config_path)

    def _refresh_access_token(self) -> None:
        env_cfg = self._cfg[self.env]
        client_id = env_cfg["client_id"]
        client_secret = env_cfg["client_secret"]
        refresh_token = env_cfg["refresh_token"]

        token_url = ENDPOINTS[self.env]
        basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
        headers = {
            "Authorization": f"Basic {basic}",
            "Content-Type": "application/x-www-form-urlencoded",
        }
        data = {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "scope": SCOPES,  # must be same subset as originally granted
        }
        resp = requests.post(token_url, headers=headers, data=data, timeout=30)
        if resp.status_code >= 400:
            raise RuntimeError(f"Refresh failed [{resp.status_code}]: {resp.text}")

        payload = resp.json()
        access_token = payload["access_token"]
        expires_in = int(payload.get("expires_in", 7200))
        # Some eBay responses also return a new refresh_token; if present, store it.
        new_refresh = payload.get("refresh_token")
        if new_refresh:
            env_cfg["refresh_token"] = new_refresh

        env_cfg["access_token"] = access_token
        env_cfg["expires_at"] = int(time.time()) + expires_in
        self._save()
