import pytest

from app import create_app
from app.services import menus


def food(food_id, name, brand, cal, sodium, carbs=30, protein=10, fat=10, sugar=5):
    """A food shaped like a foods.search.v4 result."""
    return {
        "food_id": food_id,
        "food_name": name,
        "brand_name": brand,
        "food_type": "Brand",
        "servings": {"serving": [
            {"serving_description": "100 g", "calories": "999", "sodium": "999"},
            {
                "serving_description": "1 item", "is_default": "1",
                "calories": str(cal), "sodium": str(sodium), "carbohydrate": str(carbs),
                "protein": str(protein), "fat": str(fat), "sugar": str(sugar),
            },
        ]},
    }


MENU = {
    "McDonald's": [
        food("1", "Big Mac", "McDonald's", 580, 1010, 45, 25),
        food("2", "Apple Slices", "McDonald's", 15, 0, 4, 0),
        food("6", "Ketchup Packet", "McDonald's", 10, 90, 2, 0),
        food("8", "Diet Coke - Small", "McDonald's", 0, 0, 0, 0),
        food("3", "Hamburger", "McDonald's", 250, 510, 31, 12),
        food("9", "Big Mac Bowl", "212 Meal Prep", 620, 150, 31, 52),
    ],
    "Wendy's": [
        food("4", "Plain Baked Potato", "Wendy's", 270, 25, 61, 7),
        food("5", "Dave's Single", "Wendy's", 590, 1150, 39, 29),
    ],
}


class FakeClient:
    """Stands in for fatsecret so tests never hit the real API."""

    def __init__(self):
        self.calls = []

    def search_page(self, expression, page=0, max_results=50):
        self.calls.append((expression, page))
        foods = MENU.get(expression, []) if page == 0 else []
        return foods, len(foods)


@pytest.fixture(autouse=True)
def empty_cache():
    menus.clear_cache()
    yield
    menus.clear_cache()


@pytest.fixture
def fake_client():
    return FakeClient()


@pytest.fixture
def client(fake_client):
    app = create_app(client=fake_client)
    app.config["TESTING"] = True
    return app.test_client()
