"""Groups a menu into sections like Tacos, Burritos, and Sides, based on the item name.

The rules run top to bottom and the first match wins, so order matters:
"Egg McMuffin Meal" is a meal before it is a breakfast, and "Chili Cheese Coney"
is a hot dog before it is a side. Tuned against the real menus of all ten chains.
"""

import re

from app.services.categories import DRINK, SAUCE, simple_name

PIECES = "pieces"

# Every section in the order it shows on the page
SECTION_LABELS = {
    "burgers": "Burgers",
    "sandwiches": "Sandwiches & subs",
    "chicken": "Nuggets & tenders",
    "tacos": "Tacos & chalupas",
    "burritos": "Burritos",
    "specials": "Quesadillas, nachos & more",
    "bowls": "Bowls",
    "wraps": "Wraps",
    "salads": "Salads",
    "pizza": "Pizza",
    "hotdogs": "Hot dogs",
    "other": "More items",
    "breakfast": "Breakfast",
    "meals": "Meals & combos",
    "sides": "Sides & soups",
    "sweets": "Sweets",
    PIECES: "Single ingredients",
    DRINK: "Drinks",
    SAUCE: "Sauces & extras",
}

# Sections that are not a meal by themselves
NOT_MAINS = {"sides", "sweets", PIECES, DRINK, SAUCE}

# Proteins, cheeses, and toppings some chains list alone. The whole name has to match,
# so "Grilled Chicken" is an ingredient but "Grilled Chicken Wrap" is not.
SINGLE_INGREDIENTS = r"""
tomato|red onion|bacon|bacon strip|canadian bacon|round egg|cheese|provolone|pepper jack|
genoa salami|pepperoni|sausage|jalapeños|hatch green chiles|grilled onions|english muffin|
romaine lettuce|blueberries|mandarins|steak|side of steak|chicken|barbacoa|sofritas|carnitas|
black beans|pinto beans|chicken al pastor|chipotle honey chicken|pollo asado|carne asada|
smoked brisket|meatballs|pastrami|tuna|roast beef|black forest ham|oven roasted turkey|
grilled chicken|grilled chicken, .*|rotisserie-style chicken|grilled filet|spicy filet|
chick-fil-a filet|grilled chicken breast|grilled breakfast filet|spicy breakfast filet|
chick-fil-a breakfast filet
""".replace("\n", "")

RULES = [
    (PIECES, rf"^({SINGLE_INGREDIENTS})( - \d.*)?$"),
    (PIECES, r"individual proteins|\bmeats$|croutons|crumbles|pepitas|almonds|nut blend|saltines"),
    (PIECES, r"^[\w' ]*(?<!no )(patty|patties)$|^[\w' -]*(?<!no )buns?$|^(?!.*egg).*bread$"),
    (PIECES, r"^\d+-inch wrap$|^(6-inch )?artisan flatbread$|^(crispy corn|flour) tortilla"),
    (PIECES, r"tortilla strips$|bell peppers$|^crispy onions|^supergreens|^fajita vegetables|^harvest nut granola"),
    (PIECES, r"^(white |cilantro-lime (white|brown) )?rice$|^monterey cheddar"),
    (PIECES, r"^(real|processed) swiss|^(cheddar|colby jack|pepper jack|signature|shredded|swiss style) cheese"),
    (PIECES, r"^(hot |chilled )(chick-fil-a nugget|chick-n-strips)$"),
    ("meals", r"(?<!oat)meal\b|(?<!cut )\bcombo\b|\bbiggie bag\b|\bbundles?$"),
    ("sweets", r"cookies?\b(?! crumbs)|(?<!chili )\bpie\b|\b(cheese)?cake\b|brownie|sundae|\bcones?\b|mcflurry|"
               r"frosty|sonic blast|churro|turnover|cobbler|cinnabon|cinnamon twists|cini minis|dessert|"
               r"icedream|soft serve|vanilla dish"),
    ("breakfast", r"breakfast|mcmuffin|mcgriddle|biscuit|croissan|croissonic|pancake|hotcake|french toast|"
                  r"\beggs?\b(?! roll)|egg-normous|scramble|oatmeal|hash ?brown|chick-n-minis|\bmuffin\b|"
                  r"\bbagel\b|waffles?\b(?! potato)|brioche sandwich|maple bacon burrito|sausage burrito|"
                  r"parfait|yeast rolls"),
    ("salads", r"\bsalad\b(?!.*(sandwich|bowl))"),
    ("hotdogs", r"hot dog|corn dog|\bconey\b"),
    ("sides", r"\bsoup\b|^chili\b(?!.*burrito)|chili pie|\bchili$"),
    ("bowls", r"\bbowls?\b"),
    ("wraps", r"(?<!crunch )\bwraps?\b"),
    ("burritos", r"burrito|griller|quesarito|enchirito"),
    ("tacos", r"\btacos?\b|chalupa|gordita|meximelt"),
    ("specials", r"quesadilla|nachos\b|crunch ?wrap|crunchadilla|mexican pizza|roll up|flatbread melt|"
                 r"^(avocado ranch chicken )?stacker"),
    ("pizza", r"\bpizza\b(?! sub)"),
    ("chicken", r"nugget|nuggs|\btenders?\b|\bstrips\b|chicken fries|chicken bites"),
    ("burgers", r"^(?!.*(fries|chili)$).*(burger|whopper|big mac|quarter pounder|mcdouble|daily double|"
                r"big arch|big tasty|baconator|dave's (single|double|triple)|double stack|big bacon classic|"
                r"bacon king|smasher|jumbo jack|(buttery|smashed|sourdough|double) jack)"),
    ("sides", r"fries|\btots\b|onion rings?|potato|\bmac\b|apple ?sauce|apple slices|\bbites\b|"
              r"mozz?arella|\bchips\b|\brice\b|\bbeans?\b|pintos|fruit (cup|tray)|kale|stuffed jalape|"
              r"egg roll|ched 'r'|pretzel twist|have-?sies|halfsies|dipper"),
    ("sandwiches", r"sandwich|\bsub\b|\bclub\b|fish|mccrispy|mcchicken|mcrib|chicken|roast beef|gyro|"
                   r"reuben|\bblt\b|toaster|slider|melt\b"),
]
RULES = [(section, re.compile(pattern)) for section, pattern in RULES]

# Where an item goes when no rule matches ("6-Inch Titan Turkey" is a sub)
CHAIN_DEFAULTS = {"Subway": "sandwiches", "Arby's": "sandwiches"}


def section_for(name, category, chain=None):
    """Return the section key for an item. Drinks and sauces are their own sections."""
    if category in (DRINK, SAUCE):
        return category
    simple = simple_name(name)
    for section, pattern in RULES:
        if pattern.search(simple):
            return section
    return CHAIN_DEFAULTS.get(chain, "other")


def group_items(items):
    """Split sorted items into [(label, key, items)], keeping their order inside each section."""
    groups = {key: [] for key in SECTION_LABELS}
    for item in items:
        groups[item["section"]].append(item)
    return [(SECTION_LABELS[key], key, group) for key, group in groups.items() if group]


def meal_ideas(items, count=3):
    """The first few items to suggest: real meals first, then sides and sweets.

    Items whose numbers look wrong go last, since a bad number could be why they fit.
    """
    return sorted(items, key=lambda item: (item["check"], item["section"] in NOT_MAINS))[:count]
