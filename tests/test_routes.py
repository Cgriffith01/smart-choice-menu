import json

import pytest

from app.services import places


def set_limits(client, **limits):
    client.post("/limits", data={k: str(v) for k, v in limits.items()})


def test_home_page_loads(client):
    page = client.get("/").data.decode()
    assert "Find food near me" in page and "I'm at a restaurant" in page


def test_limits_are_saved_and_shown(client):
    response = client.post("/limits", data={"max_sodium": "200", "max_carbs": ""})
    assert response.status_code == 302
    page = client.get("/").data.decode()
    assert "Max sodium 200mg" in page
    assert "Max carbs" not in page


def test_restaurant_shows_only_items_that_fit(client):
    set_limits(client, max_sodium=200)
    page = client.get("/restaurant/McDonald's").data.decode()
    assert "Apple Slices" in page
    assert "Big Mac" not in page
    assert "1 of 3 food items fit your limits" in page
    assert "Ketchup Packet" not in page and "Diet Coke" not in page


def test_restaurant_can_show_drinks_and_sauces(client):
    set_limits(client, max_sodium=200)
    page = client.get("/restaurant/McDonald's?show=food&show=drink&show=sauce").data.decode()
    assert "Diet Coke - Small" in page and "Ketchup Packet" in page


def test_restaurant_search_box_narrows_results(client):
    page = client.get("/restaurant/McDonald's?q=burger").data.decode()
    assert "Hamburger" in page and "Big Mac<" not in page


def test_unknown_restaurant_is_404(client):
    assert client.get("/restaurant/Nowhere").status_code == 404


def test_item_page_shows_sodium(client):
    page = client.get("/restaurant/McDonald's/item/1").data.decode()
    assert "Sodium" in page and "1010mg" in page


def test_nearby_api(client, monkeypatch):
    set_limits(client, max_sodium=200)
    monkeypatch.setattr(places, "fetch_fast_food", lambda lat, lon, r: [
        {"lat": 40.71, "lon": -111.90, "tags": {"brand": "McDonald's"}},
        {"lat": 40.70, "lon": -111.90, "tags": {"brand": "Wendy's"}},
    ])
    data = json.loads(client.get("/api/nearby?lat=40.70&lon=-111.90&radius=5").data)
    chains = [r["chain"] for r in data["results"]]
    assert chains == ["Wendy's", "McDonald's"]
    assert data["results"][0]["top"][0]["name"] == "Plain Baked Potato"
    assert data["results"][1]["fit_count"] == 1


def test_nearby_api_needs_location(client):
    assert client.get("/api/nearby").status_code == 400


def test_saving_limits_returns_to_the_page_you_came_from(client):
    response = client.post("/limits", data={"next": "/restaurant/Subway?sort=protein"})
    assert response.headers["Location"] == "/restaurant/Subway?sort=protein"


@pytest.mark.parametrize("bad", [
    "//evil.example", "https://evil.example", "/\\evil.example", "/\t/evil.example", "",
])
def test_saving_limits_never_leaves_the_app(client, bad):
    response = client.post("/limits", data={"next": bad})
    assert response.headers["Location"] == "/"
