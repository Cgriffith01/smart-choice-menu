"""Pages for Smart Choice Menu: limits, restaurant mode, and near me mode."""

import json

from flask import (
    Blueprint, abort, current_app, jsonify, redirect, render_template, request, url_for,
)

from app.services import menus, places
from app.services.fatsecret import FatSecretError
from app.services.categories import CATEGORY_LABELS, FOOD
from app.services.sections import PIECES, group_items, meal_ideas
from app.services.nutrition import (
    CHAINS, LIMITS, NUTRIENTS, SORT_OPTIONS, active_limits, apply_limits, match_chain, missing_numbers,
    row_stats, sort_items,
)

bp = Blueprint("main", __name__)
COOKIE = "scm_limits"
HIDDEN_COOKIE = "scm_hidden"
MAX_HIDDEN = 200       # keeps the cookie well under the 4 KB browsers allow
ONE_YEAR = 60 * 60 * 24 * 365


def to_number(value):
    value = (value or "").strip()
    try:
        number = float(value)
    except ValueError:
        return None
    return number if number >= 0 else None


def safe_next(url):
    """Only allow pages inside this app, so a link can't send people to another site.

    Browsers read "//site.com" and "/\\site.com" as outside addresses, and they skip
    hidden characters like tabs, so all of those go to the home page instead.
    """
    url = url or ""
    if not url.startswith("/") or url.startswith("//") or "\\" in url or not url.isprintable():
        return url_for("main.home")
    return url


def saved_limits():
    """The user's limits, saved in a cookie on their phone."""
    try:
        raw = json.loads(request.cookies.get(COOKIE, "{}"))
    except ValueError:
        raw = {}
    return {key: raw.get(key) if isinstance(raw.get(key), (int, float)) else None for key in LIMITS}


def hidden_items():
    """Items this person marked as not on the menu, as {chain: [food ids]}.

    Only ids are saved, since fatsecret doesn't allow storing names or nutrition.
    """
    try:
        raw = json.loads(request.cookies.get(HIDDEN_COOKIE, "{}"))
    except ValueError:
        raw = {}
    if not isinstance(raw, dict):
        return {}
    return {chain: [i for i in ids if isinstance(i, str)] for chain, ids in raw.items()
            if chain in CHAINS and isinstance(ids, list)}


def save_hidden(response, hidden):
    hidden = {chain: ids for chain, ids in hidden.items() if ids}
    response.set_cookie(
        HIDDEN_COOKIE, json.dumps(hidden, separators=(",", ":")), max_age=ONE_YEAR, samesite="Lax",
    )
    return response


def visible_menu(chain):
    """The chain's menu without the items this person hid."""
    hidden = set(hidden_items().get(chain, []))
    return [item for item in menus.load_menu(client(), chain) if item["id"] not in hidden]


def client():
    return current_app.config["FATSECRET_CLIENT"]


@bp.route("/")
def home():
    return render_template("home.html", limits=active_limits(saved_limits()))


@bp.route("/limits", methods=["GET", "POST"])
def limits():
    next_url = safe_next(request.values.get("next"))
    if request.method == "POST":
        values = {key: to_number(request.form.get(key)) for key in LIMITS}
        response = redirect(next_url)
        response.set_cookie(
            COOKIE, json.dumps({k: v for k, v in values.items() if v is not None}),
            max_age=ONE_YEAR, samesite="Lax",
        )
        return response
    return render_template("limits.html", limits=saved_limits(), fields=LIMITS, next_url=next_url,
                           hidden_count=sum(map(len, hidden_items().values())))


@bp.route("/restaurants")
def restaurants():
    return render_template("restaurants.html", chains=CHAINS)


@bp.route("/restaurant/<chain>")
def restaurant(chain):
    chain = match_chain(chain)
    if not chain:
        abort(404)
    limits = saved_limits()
    sort_by = request.args.get("sort", "sodium" if limits.get("max_sodium") is not None else "calories")
    query = request.args.get("q", "").strip().lower()
    show = [c for c in request.args.getlist("show") if c in CATEGORY_LABELS] or [FOOD]

    error, menu = None, []
    try:
        menu = visible_menu(chain)
    except FatSecretError as err:
        error = str(err)

    shown = apply_limits(menu, {}, show)
    matches = apply_limits(shown, limits)
    unknown = [{**item, "missing": missing_numbers(item, limits)} for item in shown]
    unknown = [item for item in unknown if item["missing"]]
    if query:
        matches = [item for item in matches if query in item["name"].lower()]
        unknown = [item for item in unknown if query in item["name"].lower()]
    matches = [
        {**item, "stats": row_stats(item, sort_by, limits)} for item in sort_items(matches, sort_by)
    ]

    return render_template(
        "restaurant.html",
        chain=chain, items=matches, groups=group_items(matches), total=len(shown),
        noun="food item" if show == [FOOD] else "item", limits=active_limits(limits),
        unknown=sorted(unknown, key=lambda item: item["name"]),
        unknown_labels=sorted({label for item in unknown for label in item["missing"]}),
        sort_by=sort_by, sort_options=SORT_OPTIONS, query=query, error=error,
        show=show, category_labels=CATEGORY_LABELS, hidden_count=len(hidden_items().get(chain, [])),
    )


@bp.route("/restaurant/<chain>/item/<food_id>")
def item(chain, food_id):
    chain = match_chain(chain)
    if not chain:
        abort(404)
    try:
        menu = menus.load_menu(client(), chain)
    except FatSecretError as err:
        return render_template("item.html", item=None, chain=chain, nutrients=NUTRIENTS, error=str(err))
    found = next((i for i in menu if i["id"] == food_id), None)
    if not found:
        abort(404)
    return render_template("item.html", item=found, chain=chain, nutrients=NUTRIENTS, error=None)


@bp.route("/restaurant/<chain>/item/<food_id>/hide", methods=["POST"])
def hide_item(chain, food_id):
    chain = match_chain(chain)
    if not chain or not food_id.isdigit():
        abort(404)
    hidden = hidden_items()
    if sum(map(len, hidden.values())) < MAX_HIDDEN and food_id not in hidden.get(chain, []):
        hidden.setdefault(chain, []).append(food_id)
    return save_hidden(redirect(url_for("main.restaurant", chain=chain)), hidden)


@bp.route("/hidden")
def hidden():
    error, groups = None, []
    for chain, ids in hidden_items().items():
        try:
            names = {item["id"]: item["name"] for item in menus.load_menu(client(), chain)}
        except FatSecretError as err:
            error, names = str(err), {}
        groups.append((chain, [(i, names.get(i, "Item no longer listed")) for i in ids]))
    return render_template("hidden.html", groups=groups, error=error)


@bp.route("/hidden/restore", methods=["POST"])
def restore_item():
    hidden = hidden_items()
    chain, food_id = request.form.get("chain"), request.form.get("food_id")
    if food_id in hidden.get(chain, []):
        hidden[chain].remove(food_id)
    return save_hidden(redirect(url_for("main.hidden")), hidden)


@bp.route("/near")
def near():
    return render_template("near.html", limits=active_limits(saved_limits()))


@bp.route("/api/nearby")
def api_nearby():
    try:
        lat, lon = float(request.args["lat"]), float(request.args["lon"])
    except (KeyError, ValueError):
        return jsonify(error="Location is missing."), 400
    radius = min(to_number(request.args.get("radius")) or 5, 25)
    limits = saved_limits()

    try:
        found = places.nearby_chains(places.fetch_fast_food(lat, lon, radius), lat, lon)
    except places.PlacesError as err:
        return jsonify(error=str(err)), 502

    sort_by = "sodium" if limits.get("max_sodium") is not None else "calories"
    results = []
    for chain, spot in sorted(found.items(), key=lambda pair: pair[1]["miles"]):
        try:
            menu = visible_menu(chain)
            matches = [m for m in apply_limits(menu, limits, [FOOD]) if m["section"] != PIECES]
            matches = sort_items(matches, sort_by)
        except FatSecretError as err:
            return jsonify(error=str(err)), 502
        results.append({
            "chain": chain,
            "miles": spot["miles"],
            "address": spot["address"],
            "fit_count": len(matches),
            "top": [{"name": m["name"], "calories": m["calories"], "sodium": m["sodium"]} for m in meal_ideas(matches)],
            "url": url_for("main.restaurant", chain=chain),
        })
    # Places with matches first, then by distance
    results.sort(key=lambda r: (r["fit_count"] == 0, r["miles"]))
    return jsonify(results=results, radius=radius)
