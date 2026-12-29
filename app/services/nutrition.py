"""Turns fatsecret results into menu items and checks them against the user's limits.

Nothing in here calls the API, so it is easy to test.
"""

import re

from app.services.categories import FOOD, categorize, name_key, on_menu
from app.services.off_menu import is_off_menu
from app.services.sections import section_for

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
    "saturated_fat": ("Lowest saturated fat", False),
    "protein": ("Highest protein", True),
    "fiber": ("Highest fiber", True),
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
    ("sugar", "sugar", "Total sugar", "g"),
    ("added_sugar", "added_sugars", "Added sugar", "g"),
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


def calories_look_wrong(item):
    """True if the calories don't add up from the fat, carbs, and protein.

    Fat has 9 calories a gram, carbs and protein have 4. Labels are rounded and fiber
    counts for less, so only a big gap is flagged. Drinks are skipped because alcohol
    has calories of its own.
    """
    fat, carbs, protein = item["fat"], item["carbs"], item["protein"]
    if item["category"] != FOOD or None in (fat, carbs, protein):
        return False
    high = 9 * fat + 4 * carbs + 4 * protein
    low = high - 4 * (item["fiber"] or 0)
    return item["calories"] < 0.8 * low - 15 or item["calories"] > 1.25 * high + 25


def remove_duplicates(items):
    """Keep one copy of each item.

    Same name: keep the copy whose calories add up. Same words in another order, or a
    "Value Menu" copy: only a duplicate if the calories and sodium match too.
    """
    by_name = {}
    for item in items:
        key = name_key(item["name"])
        if key not in by_name or (by_name[key]["check"] and not item["check"]):
            by_name[key] = item

    kept, seen = [], set()
    for key, item in by_name.items():
        words = key.removesuffix(" value menu").split()
        numbers = [word for word in words if word.isdigit()]
        letters = sorted(word.rstrip("s") for word in words if not word.isdigit())
        signature = (*letters, *numbers, item["calories"], item["sodium"])
        if signature not in seen:
            seen.add(signature)
            kept.append(item)
    return kept


def items_for_chain(foods, chain):
    """Keep only things you can order at this chain, with no duplicates."""
    items = []
    for food in foods:
        name = food.get("food_name")
        if not brand_matches(food.get("brand_name"), chain) or not on_menu(name) or is_off_menu(name, chain):
            continue
        item = parse_food(food)
        if item:
            item["section"] = section_for(item["name"], item["category"], chain)
            item["check"] = calories_look_wrong(item)
            items.append(item)
    return remove_duplicates(items)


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


def missing_numbers(item, limits):
    """Labels of the numbers we'd need to know if this item fits, like ["sodium"].

    Empty if we have them all, or if the item already breaks one of the limits.
    """
    needed = {key: value for key, value in limits.items() if value is not None and key in LIMITS}
    missing = [LIMITS[key][2] for key in needed if item.get(LIMITS[key][2]) is None]
    known = {key: value for key, value in needed.items() if LIMITS[key][2] not in missing}
    if not missing or not fits(item, known):
        return []
    return [label.lower() for key, _, label, _ in NUTRIENTS if key in missing]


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


def row_stats(item, sort_by, limits):
    """The numbers to show under an item in the list, like ["480mg sodium", "7g fiber"].

    Always sodium, carbs, and protein, plus whatever the user is sorting by or has a limit on.
    """
    wanted = {"sodium", "carbs", "protein", sort_by}
    wanted.update(LIMITS[key][2] for key, value in limits.items() if value is not None)
    return [
        f"{item[key]:.0f}{unit} {label.lower()}"
        for key, _, label, unit in NUTRIENTS
        if key in wanted and key != "calories" and item[key] is not None
    ]


def active_limits(limits):
    """Readable list like ["Max sodium 200mg"] for showing on the page."""
    return [
        f"{LIMITS[key][0]} {value:g}{LIMITS[key][1]}"
        for key, value in limits.items()
        if value is not None and key in LIMITS
    ]
