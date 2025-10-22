from __future__ import annotations

import json
from pathlib import Path
from typing import List, Dict, Any

from flask import Flask, render_template, request, abort
from collections import Counter


BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "data" / "products.json"


def load_products() -> List[Dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


app = Flask(__name__, static_folder="static", template_folder="templates")
app.config.from_mapping(DEBUG=True)


@app.get("/")
def index():
    """Renders the new landing page."""
    products = load_products()
    counts = Counter(p.get("category", "Uncategorized") for p in products)
    # Get the top 3 categories
    featured_categories = [
        {"name": name, "count": count} for name, count in counts.most_common(3)
    ]
    return render_template("index.html", featured_categories=featured_categories)


@app.get("/products")
def list_products():
    """Product listing with pagination.

    Query params:
      - page: 1-based page number (default 1)
      - per_page: items per page (default 10)
    """
    products = load_products()
    # Optional category filter (case-insensitive)
    category = request.args.get("category")
    current_category = None
    if category:
        category = category.strip()
        # perform case-insensitive match against category names
        products = [p for p in products if str(p.get("category", "")).lower() == category.lower()]
        current_category = category
    try:
        page = int(request.args.get("page", "1"))
    except ValueError:
        page = 1
    try:
        per_page = int(request.args.get("per_page", "10"))
    except ValueError:
        per_page = 10

    if page < 1:
        page = 1
    if per_page < 1:
        per_page = 10

    total = len(products)
    total_pages = max((total + per_page - 1) // per_page, 1)
    if page > total_pages:
        page = total_pages

    start = (page - 1) * per_page
    end = start + per_page
    items = products[start:end]

    return render_template(
        "products.html",
        products=items,
        page=page,
        per_page=per_page,
        total=total,
        total_pages=total_pages,
        current_category=current_category,
    )


@app.get("/product/<product_id>")
def product_detail(product_id: str):
    products = load_products()
    # product ids are strings (UUIDs)
    product = next((p for p in products if str(p.get("id")) == str(product_id)), None)
    if product is None:
        abort(404)
    return render_template("product_detail.html", product=product)


@app.get("/categories")
def categories():
    """List categories with counts and link to filtered product lists."""
    products = load_products()
    counts = Counter()
    for p in products:
        cat = p.get("category") or "Uncategorized"
        counts[cat] += 1

    # Build a sorted list of (category, count)
    categories_list = sorted([{"name": k, "count": v} for k, v in counts.items()], key=lambda x: x["name"].lower())
    return render_template("categories.html", categories=categories_list)


if __name__ == "__main__":
    # Run the dev server when executed directly
    app.run(host="127.0.0.1", port=8001, debug=True)
