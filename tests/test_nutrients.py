from app.services.nutrition import LIMITS, SORT_OPTIONS, items_for_chain, row_stats, sort_items
from tests.conftest import food


def with_nutrients(food_id, name, **values):
    item = food(food_id, name, "Subway", 400, 800, carbs=40, protein=20, fat=15)
    item["servings"]["serving"][1].update(values)
    return item


def menu():
    return items_for_chain([
        with_nutrients("1", "Veggie Sub", fiber="8", saturated_fat="2", added_sugars="3"),
        with_nutrients("2", "Meatball Sub", fiber="4", saturated_fat="9"),
        with_nutrients("3", "Mystery Sub"),
    ], "Subway")


def test_every_nutrient_people_look_for_has_a_limit_and_a_sort():
    limited = {field[2] for field in LIMITS.values()}
    for nutrient in ["protein", "fiber", "calories", "sodium", "saturated_fat", "sugar"]:
        assert nutrient in limited and nutrient in SORT_OPTIONS


def test_sort_by_fiber_and_saturated_fat_puts_missing_last():
    assert [i["id"] for i in sort_items(menu(), "fiber")] == ["1", "2", "3"]
    assert [i["id"] for i in sort_items(menu(), "saturated_fat")] == ["1", "2", "3"]


def test_added_sugar_is_read_when_available():
    assert [i["added_sugar"] for i in menu()] == [3.0, None, None]


def test_row_shows_what_you_sort_by_or_limit():
    item = menu()[0]
    assert row_stats(item, "calories", {}) == ["800mg sodium", "40g carbs", "20g protein"]
    assert "8g fiber" in row_stats(item, "fiber", {})
    assert "2g saturated fat" in row_stats(item, "calories", {"max_saturated_fat": 5})
    assert not any("fiber" in stat for stat in row_stats(menu()[2], "fiber", {}))


def test_item_page_explains_missing_numbers(client):
    page = client.get("/restaurant/McDonald's/item/1").data.decode()
    assert "Added sugar" in page and "n/a" in page
