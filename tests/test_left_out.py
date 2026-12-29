from app.services import menus
from app.services.nutrition import items_for_chain, missing_numbers
from tests.conftest import MENU, food


def no_number(food_id, name, *keys, cal=300, sodium=100):
    item = food(food_id, name, "McDonald's", cal, sodium)
    for key in keys:
        del item["servings"]["serving"][1][key]
    return item


def one(raw):
    return items_for_chain([raw], "McDonald's")[0]


def test_missing_number_is_reported_only_when_it_matters():
    item = one(no_number("50", "Mystery Burger", "sodium"))
    assert missing_numbers(item, {"max_sodium": 200}) == ["sodium"]
    assert missing_numbers(item, {"max_calories": 500}) == []
    assert missing_numbers(item, {}) == []


def test_item_that_breaks_a_known_limit_is_not_left_out():
    item = one(no_number("50", "Mystery Burger", "sodium", cal=900))
    assert missing_numbers(item, {"max_sodium": 200, "max_calories": 500}) == []


def menu_page(client, monkeypatch, *extra, url="/restaurant/McDonald's"):
    monkeypatch.setitem(MENU, "McDonald's", MENU["McDonald's"] + list(extra))
    menus.clear_cache()
    return " ".join(client.get(url).data.decode().split())


def test_page_lists_left_out_items(client, monkeypatch):
    client.post("/limits", data={"max_sodium": "200"})
    page = menu_page(client, monkeypatch, no_number("50", "Mystery Burger", "sodium"))
    assert "1 item left out because we don't have its sodium" in page
    assert "Mystery Burger" in page and "1 of 4 food items fit your limits" in page


def test_no_line_without_limits_or_when_search_does_not_match(client, monkeypatch):
    extra = no_number("50", "Mystery Burger", "sodium")
    assert "left out" not in menu_page(client, monkeypatch, extra)
    client.post("/limits", data={"max_sodium": "200"})
    assert "left out" not in menu_page(client, monkeypatch, extra, url="/restaurant/McDonald's?q=apple")


def test_two_missing_numbers_read_naturally(client, monkeypatch):
    client.post("/limits", data={"max_sodium": "200", "max_sugar": "10"})
    page = menu_page(client, monkeypatch, no_number("50", "Mystery Burger", "sodium"),
                     no_number("51", "Puzzle Wrap", "sugar"))
    assert "2 items left out because we don't have their sodium or total sugar" in page
