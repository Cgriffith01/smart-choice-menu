"""Turns fatsecret results into menu items and checks them against the user's limits.

Nothing in here calls the API, so it is easy to test.
"""

import re

from app.services.categories import categorize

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

# key: (label, unit, kind) where kind "max" means at most, "min" means at least
LIMITS = {
    "max_calories": ("Max calories", "", "calories"),
    "max_sodium": ("Max sodium", "mg", "sodium"),
    "max_carbs": ("Max carbs", "g", "carbs"),
    "max_sugar": ("Max sugar", "g", "sugar"),
    "max_fat": ("Max fat", "g", "fat"),
    "max_saturated_fat": ("Max saturated fat", "g", "saturated_fat"),
    "min_protein": ("Min protein", "g", "protein"),
    "min_fiber": ("Min fiber", "g", "fiber"),
}

SORT_OPTIONS = {
    "calories": ("Lowest calories", False),
    "sodium": ("Lowest sodium", False),
    "carbs": ("Lowest carbs", False),
    "sugar": ("Lowest sugar", False),
    "fat": ("Lowest fat", False),
    "protein": ("Highest protein", True),
}

NUTRIENTS = [
    # (item key, fatsecret serving key, label, unit)
    ("calories", "calories", "Calories", ""),
    ("fat", "fat", "Total fat", "g"),
    ("saturated_fat", "saturated_fat", "Saturated fat", "g"),
    ("sodium", "sodium", "Sodium", "mg"),
    ("cholesterol", "cholesterol", "Cholesterol", "mg"),
    ("carbs", "carbohydrate", "Carbs", "g"),
    ("fiber", "fiber", "Fiber", "g"),
    ("sugar", "sugar", "Sugar", "g"),
    ("protein", "protein", "Protein", "g"),
]


def normalize(name):
    """Lowercase and drop punctuation so "Chick-fil-A" matches "Chick fil A"."""
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def match_chain(name):
    """Return the chain this name belongs to, or None. Used for map results too."""
    key = normalize(name)
    for chain in CHAINS:
        if key == normalize(chain):
            return chain
    return None


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def pick_serving(food):
    """Use the serving fatsecret flags as default, otherwise the first one."""
    servings = food.get("servings", {}).get("serving", [])
    if isinstance(servings, dict):
        servings = [servings]
    if not servings:
        return None
    for serving in servings:
        if str(serving.get("is_default", "")) == "1":
            return serving
    return servings[0]


def parse_food(food):
    """Convert one foods.search.v4 result into a simple dict, or None if unusable."""
    serving = pick_serving(food)
    if not serving or _number(serving.get("calories")) is None:
        return None
    item = {
        "id": str(food.get("food_id")),
        "name": food.get("food_name", ""),
        "brand": food.get("brand_name", ""),
        "serving": serving.get("serving_description", ""),
        "category": categorize(food.get("food_name", "")),
    }
    for key, source, _, _ in NUTRIENTS:
        item[key] = _number(serving.get(source))
    return item


def brand_matches(brand_name, chain):
    """True if fatsecret's brand name is this chain.

    Allows longer official names, like "Chipotle Mexican Grill" or "Sonic Drive-In".
    """
    brand, wanted = normalize(brand_name), normalize(chain)
    return bool(brand) and brand.startswith(wanted)


def items_for_chain(foods, chain):
    """Keep only results that really belong to this chain, with no duplicates."""
    items, seen = [], set()
    for food in foods:
        if not brand_matches(food.get("brand_name"), chain):
            continue
        item = parse_food(food)
        if item and item["id"] not in seen and item["name"].lower() not in seen:
            seen.update({item["id"], item["name"].lower()})
            items.append(item)
    return items


def fits(item, limits):
    """True if the item meets every limit the user set.

    If an item is missing a value the user cares about (like sodium),
    it is left out, since we can't promise it fits.
    """
    for key, value in limits.items():
        if value is None or key not in LIMITS:
            continue
        nutrient = LIMITS[key][2]
        amount = item.get(nutrient)
        if amount is None:
            return False
        if key.startswith("max_") and amount > value:
            return False
        if key.startswith("min_") and amount < value:
            return False
    return True


def apply_limits(items, limits, categories=None):
    """Items that fit the limits. If categories is given, only those types (food, drink, sauce)."""
    return [
        item for item in items
        if fits(item, limits) and (categories is None or item.get("category") in categories)
    ]


def sort_items(items, sort_by="calories"):
    if sort_by not in SORT_OPTIONS:
        sort_by = "calories"
    highest_first = SORT_OPTIONS[sort_by][1]
    missing = float("-inf") if highest_first else float("inf")
    return sorted(
        items,
        key=lambda item: item[sort_by] if item[sort_by] is not None else missing,
        reverse=highest_first,
    )


def active_limits(limits):
    """Readable list like ["Max sodium 200mg"] for showing on the page."""
    return [
        f"{LIMITS[key][0]} {value:g}{LIMITS[key][1]}"
        for key, value in limits.items()
        if value is not None and key in LIMITS
    ]
