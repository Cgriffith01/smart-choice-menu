"""Talks to the fatsecret Platform API (Premier scope).

Keeps one access token and reuses it until it is close to expiring.
"""

import time

import requests

TOKEN_URL = "https://oauth.fatsecret.com/connect/token"
API_URL = "https://platform.fatsecret.com/rest/server.api"


class FatSecretError(Exception):
    """Raised when fatsecret returns an error or can't be reached."""


class FatSecretClient:
    def __init__(self, client_id, client_secret, scope="premier"):
        if not client_id or not client_secret:
            raise FatSecretError(
                "Missing keys. Add FATSECRET_CLIENT_ID and FATSECRET_CLIENT_SECRET to your .env file."
            )
        self.client_id = client_id
        self.client_secret = client_secret
        self.scope = scope
        self._token = None
        self._token_expires = 0

    def _get_token(self):
        if self._token and time.time() < self._token_expires - 60:
            return self._token
        try:
            response = requests.post(
                TOKEN_URL,
                auth=(self.client_id, self.client_secret),
                data={"grant_type": "client_credentials", "scope": self.scope},
                timeout=15,
            )
            response.raise_for_status()
        except requests.RequestException as err:
            raise FatSecretError(f"Could not get a fatsecret token: {err}") from err
        data = response.json()
        self._token = data["access_token"]
        self._token_expires = time.time() + int(data.get("expires_in", 86400))
        return self._token

    def _call(self, params):
        try:
            response = requests.get(
                API_URL,
                headers={"Authorization": f"Bearer {self._get_token()}"},
                params={**params, "format": "json"},
                timeout=20,
            )
            response.raise_for_status()
        except requests.RequestException as err:
            raise FatSecretError(f"Could not reach fatsecret: {err}") from err

        data = response.json()
        # fatsecret sends errors inside a normal 200 response
        if "error" in data:
            raise FatSecretError(f"API error {data['error'].get('code')}: {data['error'].get('message')}")
        return data

    def search_page(self, expression, page=0, max_results=50):
        """One page of foods.search.v4. Returns (foods, total_results).

        Each food includes its servings with full nutrition (sodium, sugar, fiber, and so on).
        """
        data = self._call({
            "method": "foods.search.v4",
            "search_expression": expression,
            "page_number": page,
            "max_results": max_results,
            "flag_default_serving": "true",
            "region": "US",
        })
        block = data.get("foods_search", {})
        foods = block.get("results", {}).get("food", [])
        if isinstance(foods, dict):
            foods = [foods]
        return foods, int(block.get("total_results", 0) or 0)
