"""Pages for Smart Choice Menu: limits, restaurant mode, and near me mode."""

import json

from flask import (
    Blueprint, abort, current_app, jsonify, redirect, render_template, request, url_for,
)

from app.services import menus, places
from app.services.fatsecret import FatSecretError
from app.services.categories import CATEGORY_LABELS, FOOD
from app.services.nutrition import (
    CHAINS, LIMITS, NUTRIENTS, SORT_OPTIONS, active_limits, apply_limits, match_chain, sort_items,
)

bp = Blueprint("main", __name__)
COOKIE = "scm_limits"


def to_number(value):
    value = (value or "").strip()
    try:
        number = float(value)
    except ValueError:
        return None
    return number if number >= 0 else None


def saved_limits():
    """The user's limits, saved in a cookie on their phone."""
    try:
        raw = json.loads(request.cookies.get(COOKIE, "{}"))
    except ValueError:
        raw = {}
    return {key: raw.get(key) if isinstance(raw.get(key), (int, float)) else None for key in LIMITS}


def client():
    return current_app.config["FATSECRET_CLIENT"]


@bp.route("/")
def home():
    return render_template("home.html", limits=active_limits(saved_limits()))


@bp.route("/limits", methods=["GET", "POST"])
def limits():
    next_url = request.values.get("next") or url_for("main.home")
    if not next_url.startswith("/"):
        next_url = url_for("main.home")
    if request.method == "POST":
        values = {key: to_number(request.form.get(key)) for key in LIMITS}
        response = redirect(next_url)
        response.set_cookie(
            COOKIE, json.dumps({k: v for k, v in values.items() if v is not None}),
            max_age=60 * 60 * 24 * 365, samesite="Lax",
        )
        return response
    return render_template("limits.html", limits=saved_limits(), fields=LIMITS, next_url=next_url)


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
        menu = menus.load_menu(client(), chain)
    except FatSecretError as err:
        error = str(err)

    matches = apply_limits(menu, limits, show)
    if query:
        matches = [item for item in matches if query in item["name"].lower()]
    matches = sort_items(matches, sort_by)

    return render_template(
        "restaurant.html",
        chain=chain, items=matches, total=len(menu), limits=active_limits(limits),
        sort_by=sort_by, sort_options=SORT_OPTIONS, query=query, error=error,
        show=show, category_labels=CATEGORY_LABELS,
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
            menu = menus.load_menu(client(), chain)
            matches = sort_items(apply_limits(menu, limits, [FOOD]), sort_by)
        except FatSecretError as err:
            return jsonify(error=str(err)), 502
        results.append({
            "chain": chain,
            "miles": spot["miles"],
            "address": spot["address"],
            "fit_count": len(matches),
            "top": [{"name": m["name"], "calories": m["calories"], "sodium": m["sodium"]} for m in matches[:3]],
            "url": url_for("main.restaurant", chain=chain),
        })
    # Places with matches first, then by distance
    results.sort(key=lambda r: (r["fit_count"] == 0, r["miles"]))
    return jsonify(results=results, radius=radius)
