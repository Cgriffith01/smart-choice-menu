from app.services.nutrition import (
    active_limits, brand_matches, apply_limits, items_for_chain, match_chain, normalize, parse_food, sort_items,
)
from tests.conftest import MENU, food


def test_parse_food_uses_default_serving():
    item = parse_food(food("1", "Big Mac", "McDonald's", 580, 1010))
    assert item["calories"] == 580
    assert item["sodium"] == 1010
    assert item["serving"] == "1 item"


def test_parse_food_skips_foods_without_servings():
    assert parse_food({"food_id": "1", "servings": {}}) is None


def test_normalize_and_match_chain():
    assert normalize("Chick-fil-A") == normalize("chick fil a")
    assert match_chain("McDonalds") == "McDonald's"
    assert match_chain("Joe's Diner") is None


def test_items_for_chain_drops_other_brands_and_duplicates():
    foods = MENU["McDonald's"] + [food("1", "Big Mac", "McDonald's", 580, 1010)]
    names = [i["name"] for i in items_for_chain(foods, "McDonald's")]
    assert names == ["Big Mac", "Apple Slices", "Ketchup Packet", "Diet Coke - Small", "Hamburger"]


def test_sodium_limit():
    items = items_for_chain(MENU["McDonald's"], "McDonald's")
    assert [i["name"] for i in apply_limits(items, {"max_sodium": 200}, ["food"])] == ["Apple Slices"]


def test_min_limit_and_blank_limits():
    items = items_for_chain(MENU["McDonald's"], "McDonald's")
    assert [i["name"] for i in apply_limits(items, {"min_protein": 20})] == ["Big Mac"]
    assert len(apply_limits(items, {"max_sodium": None})) == 5


def test_item_missing_a_value_is_left_out():
    item = {"name": "Mystery", "sodium": None, "calories": 100}
    assert apply_limits([item], {"max_sodium": 500}) == []


def test_sorting():
    items = apply_limits(items_for_chain(MENU["McDonald's"], "McDonald's"), {}, ["food"])
    assert sort_items(items, "sodium")[0]["name"] == "Apple Slices"
    assert sort_items(items, "protein")[0]["name"] == "Big Mac"
    assert sort_items(items, "nonsense")[0]["name"] == "Apple Slices"


def test_active_limits_text():
    assert active_limits({"max_sodium": 200.0, "max_carbs": None}) == ["Max sodium 200mg"]


def test_brand_matches_longer_official_names():
    assert brand_matches("Chipotle Mexican Grill", "Chipotle")
    assert brand_matches("Sonic Drive-In", "Sonic")
    assert not brand_matches("212 Meal Prep", "McDonald's")
    assert not brand_matches("", "Subway")


def test_category_filter():
    foods = MENU["McDonald's"] + [food("7", "Diet Coke - Large", "McDonald's", 0, 20)]
    items = items_for_chain(foods, "McDonald's")
    assert "Diet Coke - Large" not in [i["name"] for i in apply_limits(items, {}, ["food"])]
    assert "Diet Coke - Large" in [i["name"] for i in apply_limits(items, {}, ["food", "drink"])]
