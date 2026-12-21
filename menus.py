"""Loads a chain's whole menu from fatsecret and keeps it in memory for a while.

fatsecret only allows food_id and serving_id to be stored, so menus are never
saved to disk. They live in memory and are refreshed every few hours.
"""

import time

from app.services.nutrition import items_for_chain

CACHE_SECONDS = 6 * 60 * 60
MAX_PAGES = 14         # 14 pages x 50 = up to 700 results per chain
PAGE_SIZE = 50

# Search phrases for chains whose short name also matches other foods
# ("Chipotle" also finds chipotle flavored items from other brands)
SEARCH_TERMS = {
    "Chipotle": "Chipotle Mexican Grill",
}

_cache = {}


def load_menu(client, chain):
    """Return every item fatsecret has for this chain, using the cache when fresh."""
    cached = _cache.get(chain)
    if cached and time.time() - cached[0] < CACHE_SECONDS:
        return cached[1]

    term = SEARCH_TERMS.get(chain, chain)
    foods, empty_pages = [], 0
    for page in range(MAX_PAGES):
        page_foods, total = client.search_page(term, page=page, max_results=PAGE_SIZE)
        foods.extend(page_foods)
        if not page_foods or (page + 1) * PAGE_SIZE >= total:
            break
        # Two pages in a row with nothing from this chain means we're past its menu
        empty_pages = 0 if items_for_chain(page_foods, chain) else empty_pages + 1
        if empty_pages >= 2:
            break

    items = items_for_chain(foods, chain)
    _cache[chain] = (time.time(), items)
    return items


def clear_cache():
    _cache.clear()
