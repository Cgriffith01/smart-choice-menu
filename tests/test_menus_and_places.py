from app.services import menus, places
from tests.conftest import FakeClient


def test_menu_is_cached(fake_client):
    menus.load_menu(fake_client, "McDonald's")
    menus.load_menu(fake_client, "McDonald's")
    assert len(fake_client.calls) == 1


def test_menu_reads_more_pages_when_needed():
    class TwoPages(FakeClient):
        def search_page(self, expression, page=0, max_results=50):
            self.calls.append(page)
            from tests.conftest import food
            return [food(f"{page}-{n}", f"Item {page}-{n}", expression, 100, 100) for n in range(50)], 75

    fake = TwoPages()
    assert len(menus.load_menu(fake, "Sonic")) == 100
    assert fake.calls == [0, 1]


def test_nearby_chains_matches_brands_and_keeps_closest():
    elements = [
        {"lat": 40.70, "lon": -111.90, "tags": {"brand": "McDonald's", "addr:street": "State St"}},
        {"lat": 40.60, "lon": -111.90, "tags": {"name": "McDonalds"}},
        {"center": {"lat": 40.71, "lon": -111.91}, "tags": {"brand": "Wendy's"}},
        {"lat": 40.70, "lon": -111.90, "tags": {"name": "Joe's Tacos"}},
    ]
    found = places.nearby_chains(elements, 40.70, -111.90)
    assert set(found) == {"McDonald's", "Wendy's"}
    assert found["McDonald's"]["miles"] == 0.0
    assert found["McDonald's"]["address"] == "State St"


def test_miles_between():
    # Salt Lake City to Provo is roughly 38 miles in a straight line
    assert 36 < places.miles_between(40.7608, -111.8910, 40.2338, -111.6585) < 41
