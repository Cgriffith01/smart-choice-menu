"""Items fatsecret still lists that you can't order anymore, or never could in the US.

fatsecret doesn't say when an item is gone, so these are checked by hand against each
restaurant's own menu. Only add an item after confirming it. If a restaurant brings one
back, take it off this list. Items that vary by location don't belong here, since people
can hide those on their own phone.

Each name also covers its sizes and meals: "Big Arch" hides "Big Arch Meal" too.
"""

from app.services.categories import name_key

OFF_MENU = {
    # Checked December 29, 2026 against mcdonalds.com/us/en-us/full-menu.html
    "McDonald's": [
        "Big Chicken Cheese",
        "Big Tasty",
        "Big Arch",
        "Bacon Caesar McCrispy",
        "Hot Honey McCrispy",
        "HERSHEY'S S'mores McFlurry",
        "The HUNTRIX Meal",
        "The Saja Boys Breakfast Meal",
        "Ramyeon McShaker Fries",
    ],
}
_KEYS = {chain: [name_key(name) for name in names] for chain, names in OFF_MENU.items()}


def is_off_menu(name, chain):
    key = name_key(name)
    return any(key == gone or key.startswith(gone + " ") for gone in _KEYS.get(chain, []))
