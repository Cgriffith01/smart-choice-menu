"""Finds fast food places near a location using OpenStreetMap (free, no key)."""

import math

import requests

from app.services.nutrition import match_chain

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
METERS_PER_MILE = 1609.34


class PlacesError(Exception):
    pass


def miles_between(lat1, lon1, lat2, lon2):
    r = 3958.8  # Earth radius in miles
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def fetch_fast_food(lat, lon, radius_miles):
    """Ask OpenStreetMap for fast food places in the radius. Returns raw elements."""
    radius_m = int(radius_miles * METERS_PER_MILE)
    query = (
        f'[out:json][timeout:25];'
        f'nwr["amenity"="fast_food"](around:{radius_m},{lat},{lon});'
        f'out center tags;'
    )
    try:
        response = requests.post(
            OVERPASS_URL,
            data={"data": query},
            headers={"User-Agent": "SmartChoiceMenu/0.2 (github.com/Cgriffith01/smart-choice-menu)"},
            timeout=30,
        )
        response.raise_for_status()
    except requests.RequestException as err:
        raise PlacesError(f"Could not look up nearby restaurants: {err}") from err
    return response.json().get("elements", [])


def nearby_chains(elements, lat, lon):
    """Match map places to our chains. Returns {chain: nearest location info}."""
    nearest = {}
    for el in elements:
        tags = el.get("tags", {})
        chain = match_chain(tags.get("brand")) or match_chain(tags.get("name"))
        if not chain:
            continue
        plat = el.get("lat", el.get("center", {}).get("lat"))
        plon = el.get("lon", el.get("center", {}).get("lon"))
        if plat is None or plon is None:
            continue
        miles = miles_between(lat, lon, plat, plon)
        street = " ".join(filter(None, [tags.get("addr:housenumber"), tags.get("addr:street")]))
        if chain not in nearest or miles < nearest[chain]["miles"]:
            nearest[chain] = {
                "miles": round(miles, 1),
                "address": street or tags.get("addr:city", ""),
                "lat": plat,
                "lon": plon,
            }
    return nearest
