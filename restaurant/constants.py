from __future__ import annotations

DEFAULT_SERVINGS = 12

RECIPES: dict[str, list[dict[str, float | str]]] = {
    "Paneer Butter Masala": [
        {"ingredient": "Paneer", "unit": "kg", "qty_per_serving": 0.09},
        {"ingredient": "Tomato", "unit": "kg", "qty_per_serving": 0.07},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.05},
        {"ingredient": "Butter", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Cream", "unit": "ltr", "qty_per_serving": 0.02},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Veg Biryani": [
        {"ingredient": "Rice", "unit": "kg", "qty_per_serving": 0.12},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.04},
        {"ingredient": "Tomato", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Carrot", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Beans", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Green Peas", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Curd", "unit": "ltr", "qty_per_serving": 0.03},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Dal Tadka": [
        {"ingredient": "Lentils", "unit": "kg", "qty_per_serving": 0.08},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Tomato", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Butter", "unit": "kg", "qty_per_serving": 0.01},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Butter Naan": [
        {"ingredient": "Flour", "unit": "kg", "qty_per_serving": 0.09},
        {"ingredient": "Butter", "unit": "kg", "qty_per_serving": 0.015},
        {"ingredient": "Curd", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Masala Dosa": [
        {"ingredient": "Rice", "unit": "kg", "qty_per_serving": 0.11},
        {"ingredient": "Potato", "unit": "kg", "qty_per_serving": 0.08},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Chole Bhature": [
        {"ingredient": "Chickpeas", "unit": "kg", "qty_per_serving": 0.09},
        {"ingredient": "Flour", "unit": "kg", "qty_per_serving": 0.1},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Tomato", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Hakka Noodles": [
        {"ingredient": "Noodles", "unit": "kg", "qty_per_serving": 0.1},
        {"ingredient": "Cabbage", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Carrot", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Capsicum", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Veg Fried Rice": [
        {"ingredient": "Rice", "unit": "kg", "qty_per_serving": 0.11},
        {"ingredient": "Carrot", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Beans", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Green Peas", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Palak Paneer": [
        {"ingredient": "Spinach", "unit": "kg", "qty_per_serving": 0.1},
        {"ingredient": "Paneer", "unit": "kg", "qty_per_serving": 0.08},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.03},
        {"ingredient": "Tomato", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Cream", "unit": "ltr", "qty_per_serving": 0.01},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Mushroom Masala": [
        {"ingredient": "Mushroom", "unit": "kg", "qty_per_serving": 0.1},
        {"ingredient": "Onion", "unit": "kg", "qty_per_serving": 0.04},
        {"ingredient": "Tomato", "unit": "kg", "qty_per_serving": 0.04},
        {"ingredient": "Cream", "unit": "ltr", "qty_per_serving": 0.01},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.01},
    ],
    "Corn Cheese Balls": [
        {"ingredient": "Corn", "unit": "kg", "qty_per_serving": 0.08},
        {"ingredient": "Cheese", "unit": "kg", "qty_per_serving": 0.05},
        {"ingredient": "Flour", "unit": "kg", "qty_per_serving": 0.02},
        {"ingredient": "Oil", "unit": "ltr", "qty_per_serving": 0.015},
    ],
    "Aloo Paratha": [
        {"ingredient": "Potato", "unit": "kg", "qty_per_serving": 0.1},
        {"ingredient": "Flour", "unit": "kg", "qty_per_serving": 0.09},
        {"ingredient": "Butter", "unit": "kg", "qty_per_serving": 0.01},
        {"ingredient": "Curd", "unit": "ltr", "qty_per_serving": 0.01},
    ],
}

DISH_ALIASES: dict[str, str] = {
    "paneer butter masala": "Paneer Butter Masala",
    "pbm": "Paneer Butter Masala",
    "veg biryani": "Veg Biryani",
    "biryani": "Veg Biryani",
    "dal tadka": "Dal Tadka",
    "butter naan": "Butter Naan",
    "naan": "Butter Naan",
    "masala dosa": "Masala Dosa",
    "dosa": "Masala Dosa",
    "chole bhature": "Chole Bhature",
    "hakka noodles": "Hakka Noodles",
    "noodles": "Hakka Noodles",
    "veg fried rice": "Veg Fried Rice",
    "fried rice": "Veg Fried Rice",
    "palak paneer": "Palak Paneer",
    "mushroom masala": "Mushroom Masala",
    "corn cheese balls": "Corn Cheese Balls",
    "aloo paratha": "Aloo Paratha",
    "paratha": "Aloo Paratha",
}

SEASONAL_FACTORS: dict[str, dict[str, float]] = {
    "Tomato": {"summer": 1.12},
    "Onion": {"summer": 1.08},
    "Green Peas": {"winter": 1.15},
    "Curd": {"summer": 1.1},
    "Butter": {"winter": 1.08},
    "Cream": {"winter": 1.06},
    "Spinach": {"winter": 1.12},
    "Corn": {"monsoon": 1.05},
}

NON_VEGETARIAN_TERMS = (
    "chicken",
    "mutton",
    "fish",
    "egg",
    "beef",
    "prawn",
    "meat",
    "bacon",
    "ham",
)

VEGETARIAN_FILLER_TEMPLATES: tuple[dict[str, str], ...] = (
    {"name": "Basmati Rice Premium", "category": "dry-grocery", "unit": "kg"},
    {"name": "Whole Wheat Flour", "category": "dry-grocery", "unit": "kg"},
    {"name": "Semolina", "category": "dry-grocery", "unit": "kg"},
    {"name": "Poha", "category": "dry-grocery", "unit": "kg"},
    {"name": "Besan", "category": "dry-grocery", "unit": "kg"},
    {"name": "Rajma", "category": "dry-grocery", "unit": "kg"},
    {"name": "Black Chana", "category": "dry-grocery", "unit": "kg"},
    {"name": "Moong Dal", "category": "dry-grocery", "unit": "kg"},
    {"name": "Soya Chunks", "category": "dry-grocery", "unit": "kg"},
    {"name": "Idli Rice", "category": "dry-grocery", "unit": "kg"},
    {"name": "Tofu Cubes", "category": "dairy-veg", "unit": "kg"},
    {"name": "Greek Yogurt", "category": "dairy-veg", "unit": "ltr"},
    {"name": "Buttermilk", "category": "beverage-veg", "unit": "ltr"},
    {"name": "Mango Pulp", "category": "beverage-veg", "unit": "ltr"},
    {"name": "Tender Coconut Water", "category": "beverage-veg", "unit": "ltr"},
    {"name": "Frozen Green Peas", "category": "frozen-veg", "unit": "kg"},
    {"name": "Frozen Sweet Corn", "category": "frozen-veg", "unit": "kg"},
    {"name": "Frozen Mixed Vegetables", "category": "frozen-veg", "unit": "kg"},
    {"name": "Tomato Puree", "category": "packaged-veg", "unit": "ltr"},
    {"name": "Coconut Chutney Mix", "category": "packaged-veg", "unit": "kg"},
)

KNOWN_DISHES = tuple(RECIPES.keys())


def ingredient_catalog() -> list[dict[str, str]]:
    ingredients: dict[str, str] = {}
    for recipe in RECIPES.values():
        for item in recipe:
            ingredients[str(item["ingredient"])] = str(item["unit"])
    return [
        {"name": ingredient_name, "unit": unit}
        for ingredient_name, unit in sorted(ingredients.items())
    ]


def vegetarian_filler_catalog(count: int, start_id: int = 1) -> list[dict[str, str | int]]:
    products: list[dict[str, str | int]] = []
    template_count = len(VEGETARIAN_FILLER_TEMPLATES)
    for offset in range(count):
        template = VEGETARIAN_FILLER_TEMPLATES[offset % template_count]
        cycle = offset // template_count
        name = template["name"] if cycle == 0 else f"{template['name']} Variant {cycle + 1:04d}"
        products.append(
            {
                "product_id": start_id + offset,
                "name": name,
                "category": template["category"],
                "unit": template["unit"],
            }
        )
    return products


def season_for_month(month: int) -> str:
    if month in {3, 4, 5, 6}:
        return "summer"
    if month in {7, 8, 9}:
        return "monsoon"
    return "winter"


def seasonal_factor_for(ingredient_name: str, month: int) -> float:
    season = season_for_month(month)
    ingredient_factors = SEASONAL_FACTORS.get(ingredient_name, {})
    return ingredient_factors.get(season, 1.0)
