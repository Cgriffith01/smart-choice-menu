"""Live checks against fatsecret.

    python check_menu.py                 McDonald's menu, 5 lowest sodium foods
    python check_menu.py Taco Bell       same for another chain
    python check_menu.py --brands Chipotle
        shows which brand names fatsecret returns for a search, to fix chains that load 0 items
    python check_menu.py --coverage
        shows how many foods at each chain have a number for each nutrient
"""

import collections
import os
import sys

from dotenv import load_dotenv

from app.services.categories import FOOD
from app.services.fatsecret import FatSecretClient
from app.services.menus import load_menu
from app.services.nutrition import CHAINS, sort_items

load_dotenv()
client = FatSecretClient(os.getenv("FATSECRET_CLIENT_ID"), os.getenv("FATSECRET_CLIENT_SECRET"))
args = sys.argv[1:]

if args and args[0] == "--brands":
    term = " ".join(args[1:]) or "Chipotle"
    foods, total = client.search_page(term)
    print(f'Search "{term}": {total} total results. Brand names on the first page:\n')
    for brand, count in collections.Counter(f.get("brand_name", "(none)") for f in foods).most_common():
        print(f"  {count:>3}  {brand}")
    sys.exit()

if args and args[0] == "--coverage":
    keys = ["sodium", "saturated_fat", "fiber", "sugar", "added_sugar"]
    print(f"{'Percent of foods with a number':<32}" + "".join(f"{key:>15}" for key in keys))
    for chain in CHAINS:
        foods = [item for item in load_menu(client, chain) if item["category"] == FOOD]
        shares = [100 * sum(f[key] is not None for f in foods) / max(len(foods), 1) for key in keys]
        print(f"{chain:<32}" + "".join(f"{share:>14.0f}%" for share in shares))
    sys.exit()

chain = " ".join(args) or "McDonald's"
menu = load_menu(client, chain)
counts = collections.Counter(item["category"] for item in menu)
print(f"{chain}: {len(menu)} items loaded ({counts['food']} food, {counts['drink']} drinks, {counts['sauce']} sauces and extras)\n")
foods = [item for item in menu if item["category"] == FOOD]
for item in sort_items(foods, "sodium")[:5]:
    print(f"  {item['name']:<45} {item['calories']:>5.0f} cal  {item['sodium'] or 0:>6.0f} mg sodium")
