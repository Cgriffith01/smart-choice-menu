"""Quick connection test for the fatsecret Platform API.

1. Gets an OAuth 2.0 access token using your Client ID and Secret from .env
2. Searches for "Big Mac" to confirm data comes back
3. Checks how many results each of the 10 starter chains returns

Run from the project folder with your venv active:
    python test_fatsecret.py
"""

import os
import sys

import requests
from dotenv import load_dotenv

TOKEN_URL = "https://oauth.fatsecret.com/connect/token"
API_URL = "https://platform.fatsecret.com/rest/server.api"

CHAINS = [
    "McDonald's",
    "Burger King",
    "Wendy's",
    "Taco Bell",
    "Chick-fil-A",
    "Subway",
    "Chipotle",
    "Arby's",
    "Sonic",
    "Jack in the Box",
]


def get_token(client_id, client_secret):
    """Ask fatsecret for an access token (good for about 24 hours)."""
    response = requests.post(
        TOKEN_URL,
        auth=(client_id, client_secret),
        data={"grant_type": "client_credentials", "scope": "basic"},
        timeout=15,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def search_foods(token, query, max_results=10):
    """Search fatsecret foods and return a list of result dicts."""
    response = requests.get(
        API_URL,
        headers={"Authorization": f"Bearer {token}"},
        params={
            "method": "foods.search",
            "search_expression": query,
            "max_results": max_results,
            "format": "json",
        },
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()

    # fatsecret sends errors inside a normal 200 response
    if "error" in data:
        raise RuntimeError(f"API error {data['error'].get('code')}: {data['error'].get('message')}")

    foods = data.get("foods", {}).get("food", [])
    # A single result comes back as a dict instead of a list
    if isinstance(foods, dict):
        foods = [foods]
    return foods


def main():
    load_dotenv()
    client_id = os.getenv("FATSECRET_CLIENT_ID")
    client_secret = os.getenv("FATSECRET_CLIENT_SECRET")

    if not client_id or not client_secret:
        sys.exit("Missing keys. Add FATSECRET_CLIENT_ID and FATSECRET_CLIENT_SECRET to your .env file.")

    print("Getting access token...")
    try:
        token = get_token(client_id, client_secret)
    except requests.HTTPError as err:
        sys.exit(f"Could not get a token: {err}\nCheck your Client ID and Secret.")
    print("Token received.\n")

    print("Test search: Big Mac")
    try:
        for food in search_foods(token, "Big Mac", max_results=3):
            brand = food.get("brand_name", "Generic")
            print(f"  {brand}: {food['food_name']}")
            print(f"    {food['food_description']}")
    except RuntimeError as err:
        sys.exit(f"{err}\nIf this mentions an IP address, your whitelist may not be active yet.")
    print()

    print("Chain coverage check:")
    for chain in CHAINS:
        results = search_foods(token, chain, max_results=50)
        matches = [f for f in results if chain.lower() in f.get("brand_name", "").lower()]
        status = "found" if matches else "not found"
        print(f"  {chain:<16} {status} ({len(matches)} items in first 50 results)")


if __name__ == "__main__":
    main()
