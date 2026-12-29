# Smart Choice Menu

Smart Choice Menu helps people find fast food and restaurant meals that actually fit their diet. Instead of digging through nutrition PDFs for every chain, you set your dietary needs once and the app shows you which menu items work for you, at one restaurant or across all of them.

> Status: in active development. Restaurant mode, near me mode, and saved limits are working with live data for ten chains.

## Why I'm building this

Eating out while watching sodium, carbs, protein, or allergens usually means guessing or spending way too long reading nutrition charts. Smart Choice Menu pulls that information into one place and does the comparing for you, so making a better choice takes seconds instead of a research project.

## Features

### Working now
* **My limits** so you set your needs once (max sodium, calories, carbs, sugar, fat, saturated fat, or minimum protein and fiber) and they apply everywhere in the app
* **Restaurant mode** for when you're already in line: pick the chain and see every menu item that fits your limits, sorted by lowest sodium, calories, carbs, sugar, or fat, or highest protein
* **Near me mode** that uses your location to find nearby restaurants and shows how many items at each one fit your limits, with a few ideas from each menu
* **Food type filter** that shows food by default and hides drinks, sauce packets, and toppings, with chips to bring them back
* **Menu sections** like Tacos, Burritos, and Sides that open with a tap, so a menu with over 100 items is easy to scan
* **Hide what isn't there** with a "Not on the menu here" button, since menus vary by location and fatsecret keeps some discontinued items
* **Data checks** that remove duplicates and grocery products, and flag items whose calories don't match their fat, carbs, and protein
* **Full nutrition details** for every item, including sodium, sugar, fiber, and cholesterol
* **Mobile first design** built to be quick to use on a phone

### Starter restaurants
McDonald's, Burger King, Wendy's, Taco Bell, Chick-fil-A, Subway, Chipotle, Arby's, Sonic, and Jack in the Box

### Planned
* **Build your own meals** for Chipotle and Subway, adding up the totals for the pieces you choose
* **Online hosting with https** so Near Me works on phones
* **Group mode** that finds restaurants where everyone in your group has something that fits their needs
* **Android app** built and tested on Samsung Galaxy first, alongside the website
* **Premium tier** with extra features on top of a free version

## How it works

* **Nutrition data** comes from the fatsecret Platform API (Premier). Each chain's full menu loads in a handful of calls and is held in memory for six hours. Menus are never saved to disk, following fatsecret's data storage terms.
* **Nearby restaurants** come from OpenStreetMap, which is free and needs no API key. Places are matched to the starter chains by brand name.
* **Food, drink, or extra** is decided from each item's name with a set of tested rules, tuned against the real menus of all ten chains.

## Tech stack

* **Language:** Python
* **Web framework:** Flask
* **Data:** fatsecret Platform API and OpenStreetMap (Overpass API)
* **Frontend:** HTML, CSS, and JavaScript with a mobile first layout
* **Testing:** pytest, with a fake API client so tests never use real API calls
* **Mobile:** Progressive web app first, then a native Android build

The stack was chosen to keep hosting and development costs low while the project grows.

## Getting started

You'll need Python 3.10 or newer and a free [fatsecret Platform API](https://platform.fatsecret.com) account with Premier access.

```bash
# Clone the repository
git clone https://github.com/Cgriffith01/smart-choice-menu.git
cd smart-choice-menu

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

Create a `.env` file in the project folder with your fatsecret keys:

```
FATSECRET_CLIENT_ID=your_client_id
FATSECRET_CLIENT_SECRET=your_client_secret
```

Then run the tests and start the app:

```bash
python -m pytest
python run.py
```

Open `http://127.0.0.1:5000` in your browser.

To run it on a real web server instead of the development one, use `python serve.py` and open `http://127.0.0.1:8000`.

To check that your keys and the menu data work, run `python check_menu.py` (or add a chain name, like `python check_menu.py Taco Bell`).

## Project structure

```
smart-choice-menu/
├── app/
│   ├── routes/         # Pages and the nearby restaurants API
│   ├── services/       # fatsecret client, menu loading, filters, food types, locations
│   ├── templates/      # HTML templates
│   └── static/         # CSS
├── tests/              # Unit tests
├── check_menu.py       # Live check against the fatsecret API
├── run.py              # Starts the app for development
├── serve.py            # Starts the app on a real web server
├── requirements.txt
└── README.md
```

## Roadmap

1. ~~Collect nutrition data for a starter set of popular chains~~
2. ~~Build the core comparison logic and dietary filters~~
3. ~~Add restaurant mode, near me mode, and saved limits~~
4. Add build your own meals for Chipotle and Subway
5. Host online with https and release as a progressive web app
6. Add group mode
7. Build the Android app and explore a Premium tier

## Nutrition data disclaimer

Nutrition information comes from restaurants' published data through fatsecret and may change without notice. Smart Choice Menu is meant to help with everyday choices and is not a substitute for medical or dietary advice. Anyone with a serious allergy should confirm ingredients directly with the restaurant.

## About me

I'm Christine Griffith, a graduate student in computer science with a focus in software engineering and about 24 years of experience in the finance industry. I'm building projects that combine practical problem solving with clean, useful software.

* GitHub: [Cgriffith01](https://github.com/Cgriffith01)
* LinkedIn: [christine-griffith-1b138587](https://www.linkedin.com/in/christine-griffith-1b138587)
