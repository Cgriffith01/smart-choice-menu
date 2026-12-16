# Smart Choice Menu

Smart Choice Menu helps people find fast food and restaurant meals that actually fit their diet. Instead of digging through nutrition PDFs for every chain, you set your dietary needs once and the app shows you which menu items work for you, at one restaurant or across all of them.

> Status: in early development. This project is being planned and built in stages, starting with the core comparison features.

## Why I'm building this

Eating out while watching sodium, carbs, protein, or allergens usually means guessing or spending way too long reading nutrition charts. Smart Choice Menu pulls that information into one place and does the comparing for you, so making a better choice takes seconds instead of a research project.

## Features

### Planned for the first version
* **Nutrition comparison within a chain** so you can see the best options on one menu at a glance
* **Comparison across chains** to answer questions like "where can I get the lowest sodium hamburger?"
* **Dietary filters** to hide or show items based on needs such as gluten free, low sodium, low carb, or high protein
* **Saved profile** that remembers your preferences and applies them automatically every time you search
* **Mobile friendly interface** designed to be quick and easy to use on the go

### Planned for later
* **Group mode** that finds restaurants where everyone in your group has something that fits their needs
* **Android app** built and tested on Samsung Galaxy first, alongside the website
* **Premium tier** with extra features on top of a free version

## Tech stack

* **Language:** Python
* **Web framework:** Flask
* **Database:** SQLite for development, with a move to PostgreSQL as the data grows
* **Frontend:** HTML, CSS, and JavaScript with a mobile first layout
* **Mobile:** Progressive web app first, then a native Android build

The stack was chosen to keep hosting and development costs low while the project grows.

## Getting started

These steps will be filled in as the project develops.

```bash
# Clone the repository
git clone https://github.com/Cgriffith01/smart-choice-menu.git
cd smart-choice-menu

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
flask run
```

Then open `http://127.0.0.1:5000` in your browser.

## Project structure

```
smart-choice-menu/
├── app/
│   ├── routes/         # Page and API routes
│   ├── models/         # Database models (restaurants, menu items, profiles)
│   ├── services/       # Filtering and comparison logic
│   ├── templates/      # HTML templates
│   └── static/         # CSS, JavaScript, images
├── data/               # Restaurant nutrition data
├── tests/              # Unit tests
├── requirements.txt
└── README.md
```

## Roadmap

1. Collect and clean nutrition data for a starter set of popular chains
2. Build the database and core comparison logic
3. Add dietary filters and the search interface
4. Add user profiles with saved preferences
5. Polish the mobile experience and release as a progressive web app
6. Add group mode
7. Build the Android app and explore a Premium tier

## Nutrition data disclaimer

Nutrition information comes from restaurants' published data and may change without notice. Smart Choice Menu is meant to help with everyday choices and is not a substitute for medical or dietary advice. Anyone with a serious allergy should confirm ingredients directly with the restaurant.

## About me

I'm Christine Griffith, a graduate student in computer science with a focus in software engineering and about 24 years of experience in the finance industry. I'm building projects that combine practical problem solving with clean, useful software.

* GitHub: [Cgriffith01](https://github.com/Cgriffith01)
* LinkedIn: [christine-griffith-1b138587](https://www.linkedin.com/in/christine-griffith-1b138587)
