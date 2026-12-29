import json

from app.services import places
from app.services.nutrition import items_for_chain
from app.services.off_menu import is_off_menu
from tests.conftest import food


def test_discontinued_items_are_left_out():
    items = items_for_chain([
        food("1", "Big Chicken Cheese", "McDonald's", 700, 1200),
        food("2", "Big Arch Meal", "McDonald's", 1400, 2000),
        food("3", "HERSHEY\u2019S S\u2019mores McFlurry - Mini", "McDonald's", 300, 150),
        food("4", "Big Mac", "McDonald's", 580, 1010),
    ], "McDonald's")
    assert [i["name"] for i in items] == ["Big Mac"]


def test_off_menu_list_is_per_chain_and_whole_words():
    assert is_off_menu("Big Tasty", "McDonald's")
    assert not is_off_menu("Big Tasty", "Wendy's")
    assert not is_off_menu("Big Archway Burger", "McDonald's")


def hide(client, food_id="1", chain="McDonald's"):
    return client.post(f"/restaurant/{chain}/item/{food_id}/hide")


def test_hide_and_bring_back(client):
    response = hide(client)
    assert response.status_code == 302 and "/restaurant/McDonald" in response.headers["Location"]
    page = " ".join(client.get("/restaurant/McDonald's").data.decode().split())
    assert "Big Mac" not in page and "2 food items" in page and "1 hidden by you" in page
    assert "Hidden items (1)" in client.get("/limits").data.decode()
    assert "Big Mac" in client.get("/hidden").data.decode()

    client.post("/hidden/restore", data={"chain": "McDonald's", "food_id": "1"})
    assert "Big Mac" in client.get("/restaurant/McDonald's").data.decode()
    assert "Nothing is hidden" in client.get("/hidden").data.decode()


def test_only_ids_are_saved(client):
    hide(client)
    assert json.loads(client.get_cookie("scm_hidden").decoded_value) == {"McDonald's": ["1"]}


def test_near_me_skips_hidden_items(client, monkeypatch):
    monkeypatch.setattr(places, "fetch_fast_food", lambda lat, lon, r: [
        {"lat": 40.71, "lon": -111.90, "tags": {"brand": "McDonald's"}},
    ])
    hide(client)
    result = json.loads(client.get("/api/nearby?lat=40.70&lon=-111.90").data)["results"][0]
    assert result["fit_count"] == 2
    assert "Big Mac" not in [t["name"] for t in result["top"]]


def test_bad_hidden_cookie_is_ignored(client):
    for bad in ["not json", "[1,2]", '{"McDonald\'s": 5}', '{"Nowhere": ["1"]}']:
        client.set_cookie("scm_hidden", bad)
        assert client.get("/restaurant/McDonald's").status_code == 200
        assert client.get("/hidden").status_code == 200


def test_hide_needs_a_real_chain_and_id(client):
    assert hide(client, chain="Nowhere").status_code == 404
    assert hide(client, food_id="abc").status_code == 404
