"""Sorts menu items into food, drinks, or sauces and extras, based on the item name.

Fast food menus mix real meals with sodas, coffee sizes, and sauce packets.
Most people searching for something to eat only want the food, so the app
shows food by default and lets the user turn the others back on.
"""

import re

FOOD = "food"
DRINK = "drink"
SAUCE = "sauce"

CATEGORY_LABELS = {
    FOOD: "Food",
    DRINK: "Drinks",
    SAUCE: "Sauces & extras",
}

# Words that mean the item is real food, even if it also has a drink or sauce word.
# Example: "Honey Mustard Chicken Wrap" is food, "Coffee Cake" is food.
FOOD_WORDS = r"""
    sandwich|burger|whopper|chicken|nugget|tender|strip|wrap|taco|burrito|bowl|salad|
    quesadilla|nacho|chalupa|gordita|crunchwrap|pizza|sub|footlong|melt|fries|fry|tots|
    biscuit|muffin|mcmuffin|griddle|croissant|bagel|toast|pancake|hotcake|waffle|
    sausage|bacon|egg|beef|steak|pork|turkey|ham|fish|filet|brisket|gyro|
    dog|corn\s?dog|onion\s?ring|mozzarella|cookie|pie|cake|brownie|parfait|mcflurry|
    sundae|cone|blizzard|frosty|blast|apple\s?slices|potato|hash\s?brown|hashbrown|rice|
    tortilla|bread|patty|slider|club|meal|combo|cheeseburger|hamburger|mac\s?n|bites|poppers|
    cheesesteak|meatball|mccrispy|wrapmeal|french\s?dip|chips|apple\s?sauce|bean|includes
"""

DRINK_WORDS = r"""
    coke|coca[\s-]?cola|pepsi|sprite|fanta|dr\.?\s?pepper|mountain\s?dew|mtn\s?dew|root\s?beer|
    barq|minute\s?maid|hi-?c|powerade|gatorade|lemonade|limeade|soda|soft\s?drink|fountain|
    tea|coffee|latte|cappuccino|americano|espresso|mocha|macchiato|frappe|frappé|cold\s?brew|
    smoothie|shake|slush|freeze|float|refresher|juice|water|dasani|milk|cocoa|hot\s?chocolate|
    drink|beverage|punch|agua\s?fresca|sweet\s?tea
"""

# Always an extra, even when a food is named: "Taco Sauce Packet", "BBQ Dip Cup"
PACKET_WORDS = r"""
    packet|dip\s?cup|sauce\s?cup|add-?in
"""

# Drink brands whose names have no drink word, checked before food words
# (Powerade "Mountain Blast" would otherwise match the Sonic Blast dessert)
DRINK_BRANDS = r"""
    powerade|gatorade|g2|mello\s?yello|canada\s?dry|ginger\s?ale|big\s?red|starry|
    sparkling\s?energy|mtn\s?dew|mountain\s?dew|baja\s?blast|rockstar|refresca|
    beer|lager|ale|seltzer|vodka|rum|tequila|margarita|corona|heineken|coors|michelob|miller|
    yuengling|white\s?claw|cerveza|whiskey|budweiser|bud\s?light|busch|pabst|modelo|pacifico|stella
"""

# Clear sauce words: a sauce or extra unless the name is a food or drink
STRONG_SAUCE_WORDS = r"""
    ketchup|mayonnaise|mayo|mustard|jelly|jam|syrup|creamer|dressing|vinaigrette|
    dipping\s?sauce
"""

# Other sauce words, also only a sauce when no food or drink word is in the name
WEAK_SAUCE_WORDS = r"""
    sauce|dip|salsa|guacamole|guac|queso|sour\s?cream|honey|butter|spread|seasoning|
    pico|relish|gravy|aioli|ranch|bbq|barbeque|barbecue|buffalo|cheese\s?slice|american\s?cheese|
    vinegar|sriracha|teriyaki|oil
"""


# Single toppings some chains list as their own items (mostly Subway)
TOPPINGS = {
    "lettuce", "spinach", "cucumbers", "tomatoes", "onions", "red onions", "pickles", "olives",
    "banana peppers", "green peppers", "jalapeno peppers", "jalapeño peppers", "salt", "pepper",
    "oregano", "parmesan grated", "green chiles", "avocado",
}


# Things fatsecret lists under a chain that you can't order there: groceries and ice buckets
NOT_ON_MENU_RE = re.compile(
    r"\b(taco seasoning|seasoning mix)\b|\btaco shells$|^frozen french fries$|^ice (scoop|bucket)"
)

# Extras whose names have a food word in them, like "Taco Salad Dressing" or "Spicy Bean Dip"
EXTRA_RE = re.compile(
    r"^(?!.*\b(chips|apple|french)\b).*\b(sauce|dip)$|^(\w+ )?nacho cheese$|\bsalad dressing$|"
    r"\bdipping cup\b|\b(topping|garnish|puree)$|\bmayo - |^pancake syrup$|"
    r"^(subkrunch|giardiniera|baja chipotle) sandwich$|^red chimichurri$"
)

# Drinks whose names have no drink word or have a food word, like "Red Sangria" or "Shark Bite"
NAMED_DRINK_RE = re.compile(
    r"\b(flybird|limonada|sangria|prosecco|red wine|sparkling wine|red bull|red flash|sun drop|shark bite|"
    r"cocoberry cream|twisted (lime|flamingo)|simply orange|milkshake|cream cooler|lowfat chocolate)\b|"
    r"^(dragon fruit|blood orange) (small|medium|large|mini)|\brt 44\b"
)


def simple_name(name):
    """Lowercase name without notes in parentheses or a plain size, for matching rules."""
    name = (name or "").replace("\u2018", "'").replace("\u2019", "'").lower()
    name = re.sub(r"\(.*?\)", "", name)
    name = re.sub(r" - kids$", "", name.strip())
    name = re.sub(r" - (regular|large)$", "", name)
    return re.sub(r"\s+", " ", name).strip(" ,")


def name_key(name):
    """Same key for "Black Beans" and "Black Beans (V)", or for curly and straight quotes."""
    name = re.sub(r"\(v\)", "", (name or "").lower())
    name = re.sub(r"\bpk\b", "pack", name).replace("count", "ct").replace("hash brown", "hashbrown")
    return " ".join(re.findall(r"\w+", name))


def on_menu(name):
    """False for grocery products and other things you can't order at the restaurant."""
    return not NOT_ON_MENU_RE.search(simple_name(name))


def _compile(words):
    cleaned = "".join(words.split())
    return re.compile(rf"\b(?:{cleaned})s?\b", re.IGNORECASE)


PACKET_RE = _compile(PACKET_WORDS)
# A size of 8 fl oz or more with no food word is a drink, like "Pacifico - 12oz"
DRINK_SIZE_RE = re.compile(r"\b([89]|[1-9]\d)\s?(fl\.?\s?)?oz\b", re.IGNORECASE)
DRINK_BRAND_RE = _compile(DRINK_BRANDS)
FOOD_RE = _compile(FOOD_WORDS)
DRINK_RE = _compile(DRINK_WORDS)
STRONG_SAUCE_RE = _compile(STRONG_SAUCE_WORDS)
WEAK_SAUCE_RE = _compile(WEAK_SAUCE_WORDS)


def categorize(name):
    """Return FOOD, DRINK, or SAUCE for a menu item name."""
    name = name or ""
    base = re.sub(r"\(.*?\)", "", name).split(",")[0].strip().lower()
    if base in TOPPINGS:
        return SAUCE
    # Subway names its sauces "Buffalo Sauce Sandwich", so judge the name without that word
    if re.search(r"\bsandwich$", name.strip(), re.IGNORECASE):
        rest = re.sub(r"\s*sandwich$", "", name.strip(), flags=re.IGNORECASE)
        if not FOOD_RE.search(rest) and (STRONG_SAUCE_RE.search(rest) or WEAK_SAUCE_RE.search(rest)):
            return SAUCE
    if PACKET_RE.search(name):
        return SAUCE
    simple = simple_name(name)
    if EXTRA_RE.search(simple):
        return SAUCE
    if NAMED_DRINK_RE.search(simple):
        return DRINK
    if DRINK_BRAND_RE.search(name):
        return DRINK
    if FOOD_RE.search(name):
        return FOOD
    if DRINK_RE.search(name) or DRINK_SIZE_RE.search(name):
        return DRINK
    if STRONG_SAUCE_RE.search(name) or WEAK_SAUCE_RE.search(name):
        return SAUCE
    return FOOD
