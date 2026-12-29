import pytest

from app.services.categories import DRINK, FOOD, SAUCE, categorize, on_menu
from app.services.nutrition import items_for_chain
from app.services.sections import group_items, meal_ideas, section_for
from tests.conftest import food


@pytest.mark.parametrize("chain, name, section", [
    ("Taco Bell", "Crunchy Taco Supreme", "tacos"),
    ("Taco Bell", "Chili Cheese Burrito (Regional)", "burritos"),
    ("Taco Bell", "Breakfast Crunchwrap - Sausage Patty", "breakfast"),
    ("Taco Bell", "Crunchwrap Supreme", "specials"),
    ("Taco Bell", "Nacho Fries", "sides"),
    ("Taco Bell", "Black Beans (V)", "pieces"),
    ("McDonald's", "Egg McMuffin Meal", "meals"),
    ("McDonald's", "Fruit & Maple Oatmeal", "breakfast"),
    ("McDonald's", "Hamburger Patty", "pieces"),
    ("McDonald's", "Big Mac", "burgers"),
    ("Burger King", "Chicken Fries - 8 Pieces", "chicken"),
    ("Wendy's", "Dave\u2019S Triple with Cheese No Bun", "burgers"),
    ("Wendy's", "Baconator Fries", "sides"),
    ("Chick-fil-A", "Berry Parfait w/ Granola", "breakfast"),
    ("Chick-fil-A", "Chick-Fil-A Waffle Potato Fries - Small", "sides"),
    ("Subway", "Tuna", "pieces"),
    ("Subway", "Pepperoni, (3 Slices)", "pieces"),
    ("Subway", "Tuna - Protein Bowls", "bowls"),
    ("Subway", "6-inch Titan Turkey", "sandwiches"),
    ("Subway", "Cold Cut Combo - Deli Classics", "sandwiches"),
    ("Chipotle", "Steak - Kids", "pieces"),
    ("Sonic", "Chili Cheese Coney", "hotdogs"),
    ("Sonic", "Fritos Chili Pie Small", "sides"),
    ("Jack in the Box", "Egg Roll - 3 pieces", "sides"),
    ("Jack in the Box", "Mystery Item", "other"),
])
def test_items_land_in_the_right_section(chain, name, section):
    assert section_for(name, categorize(name), chain) == section


@pytest.mark.parametrize("name, category", [
    ("Spicy Bean Dip", SAUCE), ("Medium Nacho Cheese", SAUCE), ("Taco Salad Dressing", SAUCE),
    ("Chips and Nacho Cheese Sauce", FOOD), ("Buddy Fruits Apple Sauce", FOOD), ("Classic French Dip", FOOD),
    ("Cool Chicken Wrap w/ Fat Free Italian Dressing", FOOD),
    ("Red Sangria", DRINK), ("Shark Bite Mini", DRINK), ("Strawberry Milkshake", DRINK),
    ("Red Wine Vinegar Sandwich", SAUCE), ("Blood Orange Add-In RT 44", SAUCE),
])
def test_tricky_food_drink_and_sauce_names(name, category):
    assert categorize(name) == category


def test_groceries_are_not_on_the_menu():
    assert not on_menu("Reduced Sodium Taco Seasoning Mix")
    assert not on_menu("Taco Shells") and not on_menu("Ice Scoop")
    assert on_menu("Fresco Hard Shell Beef Taco")


def taco_bell(*foods):
    return items_for_chain(list(foods), "Taco Bell")


def test_duplicates_are_removed():
    items = taco_bell(
        food("1", "Bean Burrito", "Taco Bell", 360, 1080), food("2", "Bean Burrito (V)", "Taco Bell", 360, 1080),
        food("3", "Bean Burrito - Value Menu", "Taco Bell", 360, 1080),
        food("4", "Cheese Quesadilla", "Taco Bell", 440, 980), food("5", "Quesadilla - Cheese (V)", "Taco Bell", 440, 980),
    )
    assert [i["name"] for i in items] == ["Bean Burrito", "Cheese Quesadilla"]


def test_different_sizes_are_not_duplicates():
    items = taco_bell(
        food("1", "Cinnabon Delights (2 Pack)", "Taco Bell", 170, 70),
        food("2", "Cinnabon Delights (12 Pack)", "Taco Bell", 1010, 430),
        food("3", "Loaded Nachos", "Taco Bell", 450, 930),
        food("4", "Loaded Nachos - Value Menu", "Taco Bell", 300, 600),
    )
    assert len(items) == 4


def test_the_copy_with_good_calories_wins():
    items = taco_bell(
        food("1", "Chips and Nacho Cheese Sauce", "Taco Bell", 60, 280, carbs=24, protein=3, fat=13),
        food("2", "Chips and Nacho Cheese Sauce (V)", "Taco Bell", 220, 280, carbs=24, protein=3, fat=13),
    )
    assert [(i["calories"], i["check"]) for i in items] == [(220, False)]


def test_calorie_check():
    items = taco_bell(
        food("1", "Low Taco", "Taco Bell", 60, 280, carbs=24, protein=3, fat=13),
        food("2", "High Taco", "Taco Bell", 550, 280, carbs=23, protein=20, fat=15),
        food("3", "Good Taco", "Taco Bell", 170, 310, carbs=13, protein=8, fat=9),
        food("4", "Red Sangria", "Taco Bell", 330, 35, carbs=28, protein=0, fat=0),
    )
    assert {i["name"]: i["check"] for i in items} == {
        "Low Taco": True, "High Taco": True, "Good Taco": False, "Red Sangria": False,
    }


def test_groups_and_ideas_put_meals_first():
    items = taco_bell(
        food("1", "Cinnamon Twists", "Taco Bell", 170, 150, carbs=27, protein=2, fat=6),
        food("2", "Crunchy Taco", "Taco Bell", 170, 310, carbs=13, protein=8, fat=9),
    )
    assert [label for label, _, _ in group_items(items)] == ["Tacos & chalupas", "Sweets"]
    assert [i["name"] for i in meal_ideas(items)] == ["Crunchy Taco", "Cinnamon Twists"]


def test_menu_page_shows_sections_and_plain_count(client):
    page = " ".join(client.get("/restaurant/McDonald's").data.decode().split())
    assert "3 food items" in page and "fit your limits" not in page
    assert "<span>Burgers</span>" in page and "<span>Sides &amp; soups</span>" in page
