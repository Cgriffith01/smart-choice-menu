import pytest

from app.services.categories import DRINK, FOOD, SAUCE, categorize


@pytest.mark.parametrize("name, expected", [
    # Food, even with sauce or drink words in the name
    ("Big Mac", FOOD),
    ("Honey Mustard Chicken Wrap", FOOD),
    ("Sonic Cheeseburger With Ketchup & Mayo", FOOD),
    ("Crispy Chicken Sandwich (No Mayo)", FOOD),
    ("Chicken and Waffle No Syrup", FOOD),
    ("Chips and Guacamole", FOOD),
    ("World Famous Fries - Small", FOOD),
    ("Medium Vanilla Frosty", FOOD),
    ("Turkey (Includes Pepper Jack Cheese and Mayonnaise)", FOOD),
    ("Buddy Fruits Apple Sauce", FOOD),
    ("Roast Beef Sandwich No Bun", FOOD),
    # Drinks
    ("Diet Coke - Large", DRINK),
    ("McCafé Premium Roast Coffee - Small", DRINK),
    ("Iced Coffee with Creamer", DRINK),
    ("Strawberry Shake - Small", DRINK),
    ("Powerade Mountain Berry Blast - Small", DRINK),
    ("Mtn Dew Baja Blast Zero Sugar - 16oz", DRINK),
    ("Pacifico - 12oz", DRINK),
    ("Dasani Water", DRINK),
    # Sauces and extras
    ("Ketchup Packet", SAUCE),
    ("Jalapeno Honey Mustard Dipping Sauce", SAUCE),
    ("Polynesian Sauce", SAUCE),
    ("BBQ Sauce Dip Cup", SAUCE),
    ("Hot Taco Sauce - 1 packet", SAUCE),
    ("Buffalo Sauce Sandwich", SAUCE),
    ("Mustard, Yellow Sandwich", SAUCE),
    ("Lettuce", SAUCE),
    ("Olives, Black (3 Rings)", SAUCE),
    ("Cherry Add-In Small", SAUCE),
    ("Vanilla Creamer", SAUCE),
])
def test_categorize(name, expected):
    assert categorize(name) == expected
