"""Ingredient pantry + meal recipes for customizable plate editing."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Ingredient:
    """Nutrition for ONE unit (see unit label), used to scale recipes."""

    id: str
    name: str
    unit: str  # g | ml | tbsp | tsp | piece | cup
    unit_label: str
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float = 0.0
    sugar_g: float = 0.0
    sodium_mg: float = 0.0
    # How much of this ingredient counts toward hidden macros
    counts_as_oil: bool = False
    counts_as_added_sugar: bool = False
    counts_as_salt: bool = False
    category: str = "other"


@dataclass(frozen=True)
class RecipePart:
    ingredient_id: str
    default_amount: float
    min_amount: float
    max_amount: float
    step: float
    role: str  # base | filling | oil | spice | side | topping | protein | veg
    required: bool = True
    hint: str = ""


@dataclass(frozen=True)
class MealRecipe:
    food_id: str
    title: str
    description: str
    parts: tuple[RecipePart, ...]


# ---------------------------------------------------------------------------
# Pantry — values are approximate per listed unit (educational estimates)
# ---------------------------------------------------------------------------

INGREDIENTS: dict[str, Ingredient] = {
    # Oils & fats
    "cooking_oil": Ingredient(
        "cooking_oil", "Cooking oil", "g", "g (≈1 tbsp = 14g)",
        9, 0, 0, 1, counts_as_oil=True, category="oil",
    ),
    "ghee": Ingredient(
        "ghee", "Ghee", "g", "g (≈1 tbsp = 14g)",
        9, 0, 0, 1, counts_as_oil=True, category="oil",
    ),
    "butter": Ingredient(
        "butter", "Butter", "g", "g",
        7.2, 0.01, 0, 0.8, counts_as_oil=True, category="oil",
    ),
    "olive_oil": Ingredient(
        "olive_oil", "Olive oil / dressing oil", "g", "g",
        9, 0, 0, 1, counts_as_oil=True, category="oil",
    ),
    # Sweeteners
    "honey": Ingredient(
        "honey", "Honey", "g", "g (≈1 tsp = 7g)",
        3.0, 0, 0.82, 0, sugar_g=0.82, counts_as_added_sugar=True, category="sweetener",
    ),
    "sugar": Ingredient(
        "sugar", "Sugar", "g", "g",
        3.9, 0, 1.0, 0, sugar_g=1.0, counts_as_added_sugar=True, category="sweetener",
    ),
    # Salt
    "salt": Ingredient(
        "salt", "Salt", "g", "g (≈1/4 tsp = 1.5g)",
        0, 0, 0, 0, sodium_mg=387, counts_as_salt=True, category="seasoning",
    ),
    # Grains / batter
    "dosa_batter": Ingredient(
        "dosa_batter", "Dosa batter (rice + urad)", "g", "g cooked batter spread",
        1.2, 0.03, 0.25, 0.01, fiber_g=0.01, sodium_mg=0.5, category="grain",
    ),
    "bread_slice": Ingredient(
        "bread_slice", "Bread slice", "piece", "slice",
        80, 3, 14, 1, fiber_g=1.2, sugar_g=1.5, sodium_mg=150, category="grain",
    ),
    "oats": Ingredient(
        "oats", "Rolled oats", "g", "g dry",
        3.8, 0.13, 0.67, 0.07, fiber_g=0.1, sugar_g=0.01, sodium_mg=0.2, category="grain",
    ),
    "brown_rice": Ingredient(
        "brown_rice", "Brown rice (cooked)", "g", "g cooked",
        1.1, 0.026, 0.23, 0.009, fiber_g=0.018, sodium_mg=0.05, category="grain",
    ),
    "white_rice": Ingredient(
        "white_rice", "White rice (cooked)", "g", "g cooked",
        1.3, 0.027, 0.28, 0.003, fiber_g=0.004, sodium_mg=0.05, category="grain",
    ),
    "quinoa": Ingredient(
        "quinoa", "Quinoa (cooked)", "g", "g cooked",
        1.2, 0.044, 0.21, 0.019, fiber_g=0.028, sodium_mg=0.07, category="grain",
    ),
    "tortilla": Ingredient(
        "tortilla", "Wheat tortilla / wrap", "piece", "piece",
        140, 4, 24, 3.5, fiber_g=2, sugar_g=1, sodium_mg=300, category="grain",
    ),
    "burger_bun": Ingredient(
        "burger_bun", "Burger bun", "piece", "bun",
        150, 5, 28, 2.5, fiber_g=1.5, sugar_g=4, sodium_mg=260, category="grain",
    ),
    "potato_fries": Ingredient(
        "potato_fries", "French fries", "g", "g",
        3.1, 0.034, 0.38, 0.15, fiber_g=0.03, sodium_mg=2.1, category="fried",
    ),
    # Fillings / veg / proteins
    "potato_masala": Ingredient(
        "potato_masala", "Potato masala filling", "g", "g",
        1.0, 0.02, 0.18, 0.03, fiber_g=0.02, sugar_g=0.01, sodium_mg=2.5, category="filling",
    ),
    "sambar_dal": Ingredient(
        "sambar_dal", "Sambar / dal", "g", "g (ladle ≈ 80–100g)",
        0.7, 0.04, 0.1, 0.015, fiber_g=0.025, sugar_g=0.01, sodium_mg=2.8, category="dal",
    ),
    "coconut_chutney": Ingredient(
        "coconut_chutney", "Coconut chutney", "g", "g",
        1.8, 0.02, 0.06, 0.16, fiber_g=0.02, sugar_g=0.02, sodium_mg=3.0, category="side",
    ),
    "avocado": Ingredient(
        "avocado", "Avocado", "g", "g",
        1.6, 0.02, 0.085, 0.15, fiber_g=0.07, sugar_g=0.007, sodium_mg=0.07, category="veg",
    ),
    "greek_yogurt": Ingredient(
        "greek_yogurt", "Greek yogurt", "g", "g",
        0.97, 0.09, 0.036, 0.05, sugar_g=0.032, sodium_mg=0.36, category="dairy",
    ),
    "berries": Ingredient(
        "berries", "Berries", "g", "g",
        0.5, 0.007, 0.12, 0.003, fiber_g=0.03, sugar_g=0.07, category="fruit",
    ),
    "granola": Ingredient(
        "granola", "Granola", "g", "g",
        4.5, 0.1, 0.64, 0.18, fiber_g=0.07, sugar_g=0.2, sodium_mg=0.5,
        counts_as_added_sugar=False, category="grain",
    ),
    "chicken": Ingredient(
        "chicken", "Grilled chicken", "g", "g cooked",
        1.65, 0.31, 0, 0.036, sodium_mg=0.7, category="protein",
    ),
    "salmon": Ingredient(
        "salmon", "Salmon", "g", "g cooked",
        2.08, 0.22, 0, 0.13, sodium_mg=0.6, category="protein",
    ),
    "paneer": Ingredient(
        "paneer", "Paneer", "g", "g",
        2.65, 0.18, 0.012, 0.21, sugar_g=0.01, sodium_mg=0.2, category="protein",
    ),
    "egg": Ingredient(
        "egg", "Egg", "piece", "large egg",
        72, 6.3, 0.4, 4.8, sodium_mg=71, category="protein",
    ),
    "spinach": Ingredient(
        "spinach", "Spinach", "g", "g",
        0.23, 0.029, 0.036, 0.004, fiber_g=0.022, sodium_mg=0.8, category="veg",
    ),
    "mixed_salad": Ingredient(
        "mixed_salad", "Mixed salad greens & veg", "g", "g",
        0.2, 0.015, 0.04, 0.002, fiber_g=0.02, sugar_g=0.015, sodium_mg=0.3, category="veg",
    ),
    "hummus": Ingredient(
        "hummus", "Hummus", "g", "g",
        1.7, 0.07, 0.14, 0.1, fiber_g=0.05, sodium_mg=3.5, category="spread",
    ),
    "quinoa_veg": Ingredient(
        "quinoa_veg", "Roasted vegetables", "g", "g",
        0.5, 0.015, 0.09, 0.015, fiber_g=0.03, sugar_g=0.04, sodium_mg=1.0, category="veg",
    ),
    "chickpeas": Ingredient(
        "chickpeas", "Chickpeas (cooked)", "g", "g",
        1.6, 0.09, 0.27, 0.026, fiber_g=0.076, sodium_mg=0.07, category="protein",
    ),
    "beef_patty": Ingredient(
        "beef_patty", "Beef patty", "g", "g cooked",
        2.5, 0.25, 0, 0.17, sodium_mg=3.5, category="protein",
    ),
    "cheese_slice": Ingredient(
        "cheese_slice", "Cheese slice", "piece", "slice",
        70, 4, 0.5, 6, sodium_mg=180, category="dairy",
    ),
    "mixed_nuts": Ingredient(
        "mixed_nuts", "Mixed nuts", "g", "g",
        6.0, 0.2, 0.2, 0.53, fiber_g=0.1, sugar_g=0.04, sodium_mg=0.5, category="snack",
    ),
    "chia_seeds": Ingredient(
        "chia_seeds", "Chia seeds", "g", "g",
        4.9, 0.17, 0.42, 0.31, fiber_g=0.34, sodium_mg=0.16, category="seed",
    ),
    "milk": Ingredient(
        "milk", "Milk", "ml", "ml",
        0.42, 0.034, 0.05, 0.01, sugar_g=0.05, sodium_mg=0.44, category="dairy",
    ),
    "plant_milk": Ingredient(
        "plant_milk", "Plant milk (unsweetened)", "ml", "ml",
        0.15, 0.005, 0.01, 0.01, sugar_g=0.002, sodium_mg=0.5, category="dairy",
    ),
    "berry_blend": Ingredient(
        "berry_blend", "Frozen berry blend", "g", "g",
        0.5, 0.007, 0.12, 0.003, fiber_g=0.03, sugar_g=0.08, category="fruit",
    ),
    "soda_syrup": Ingredient(
        "soda_syrup", "Sweetened soft-drink base", "ml", "ml",
        0.42, 0, 0.11, 0, sugar_g=0.11, sodium_mg=0.1,
        counts_as_added_sugar=True, category="drink",
    ),
    "tikka_marinade": Ingredient(
        "tikka_marinade", "Tikka marinade / spices", "g", "g",
        1.2, 0.03, 0.1, 0.05, sugar_g=0.04, sodium_mg=8.0, category="seasoning",
    ),
}


def get_ingredient(ingredient_id: str) -> Optional[Ingredient]:
    return INGREDIENTS.get(ingredient_id)


# ---------------------------------------------------------------------------
# Recipes per catalog meal — amounts are editable defaults
# ---------------------------------------------------------------------------

MEAL_RECIPES: dict[str, MealRecipe] = {
    "masala_dosa": MealRecipe(
        "masala_dosa",
        "Masala Dosa — customize your plate",
        "Adjust batter, potato masala, oil, dal/sambar, chutney, and salt to match your actual dosa.",
        (
            RecipePart("dosa_batter", 120, 60, 220, 10, "base", True, "How large/thick was the dosa?"),
            RecipePart("potato_masala", 100, 0, 200, 10, "filling", True, "Potato masala inside"),
            RecipePart("cooking_oil", 14, 0, 40, 2, "oil", True, "Oil used on tawa / for frying"),
            RecipePart("sambar_dal", 80, 0, 250, 10, "side", False, "Dal / sambar on the side"),
            RecipePart("coconut_chutney", 30, 0, 80, 5, "side", False, "Coconut chutney"),
            RecipePart("salt", 1.5, 0, 4, 0.5, "spice", False, "Extra salt beyond filling"),
        ),
    ),
    "avocado_toast": MealRecipe(
        "avocado_toast",
        "Avocado Toast — customize",
        "Tune bread, avocado amount, and oil/salt drizzle.",
        (
            RecipePart("bread_slice", 1, 1, 3, 1, "base", True, "Number of bread slices"),
            RecipePart("avocado", 70, 30, 150, 5, "topping", True, "Mashed avocado"),
            RecipePart("olive_oil", 5, 0, 20, 1, "oil", False, "Oil drizzle"),
            RecipePart("salt", 0.8, 0, 3, 0.2, "spice", False, "Seasoning salt"),
        ),
    ),
    "greek_yogurt_bowl": MealRecipe(
        "greek_yogurt_bowl",
        "Greek Yogurt Bowl — customize",
        "Change yogurt, berries, granola, and honey.",
        (
            RecipePart("greek_yogurt", 170, 80, 300, 10, "base", True),
            RecipePart("berries", 80, 0, 200, 10, "topping", False),
            RecipePart("granola", 25, 0, 60, 5, "topping", False),
            RecipePart("honey", 12, 0, 40, 2, "sweetener", False, "Added honey / syrup"),
        ),
    ),
    "oat_porridge": MealRecipe(
        "oat_porridge",
        "Oat Porridge — customize",
        "Adjust oats, milk, and sweetener.",
        (
            RecipePart("oats", 40, 20, 80, 5, "base", True),
            RecipePart("milk", 200, 0, 400, 20, "base", False, "Dairy milk"),
            RecipePart("plant_milk", 0, 0, 400, 20, "base", False, "Or plant milk"),
            RecipePart("honey", 8, 0, 30, 2, "sweetener", False),
            RecipePart("salt", 0.3, 0, 2, 0.1, "spice", False),
        ),
    ),
    "grilled_chicken_salad": MealRecipe(
        "grilled_chicken_salad",
        "Grilled Chicken Salad — customize",
        "Set chicken weight, greens, and dressing oil.",
        (
            RecipePart("chicken", 150, 50, 300, 10, "protein", True),
            RecipePart("mixed_salad", 160, 80, 300, 10, "veg", True),
            RecipePart("olive_oil", 12, 0, 35, 1, "oil", True, "Dressing / cooking oil"),
            RecipePart("salt", 1.2, 0, 4, 0.2, "spice", False),
        ),
    ),
    "quinoa_buddha_bowl": MealRecipe(
        "quinoa_buddha_bowl",
        "Quinoa Buddha Bowl — customize",
        "Balance quinoa, veg, chickpeas, and oil.",
        (
            RecipePart("quinoa", 150, 60, 280, 10, "base", True),
            RecipePart("quinoa_veg", 120, 40, 250, 10, "veg", True),
            RecipePart("chickpeas", 80, 0, 200, 10, "protein", False),
            RecipePart("olive_oil", 10, 0, 30, 1, "oil", False),
            RecipePart("salt", 1.0, 0, 3, 0.2, "spice", False),
        ),
    ),
    "veggie_wrap": MealRecipe(
        "veggie_wrap",
        "Veggie Hummus Wrap — customize",
        "Change wrap count, hummus, veg, and oil.",
        (
            RecipePart("tortilla", 1, 1, 2, 1, "base", True),
            RecipePart("hummus", 50, 15, 100, 5, "spread", True),
            RecipePart("mixed_salad", 80, 30, 180, 10, "veg", True),
            RecipePart("olive_oil", 5, 0, 20, 1, "oil", False),
            RecipePart("salt", 0.5, 0, 2, 0.1, "spice", False),
        ),
    ),
    "salmon_rice": MealRecipe(
        "salmon_rice",
        "Salmon & Brown Rice — customize",
        "Set salmon portion, rice, and oil.",
        (
            RecipePart("salmon", 150, 60, 250, 10, "protein", True),
            RecipePart("brown_rice", 150, 50, 300, 10, "base", True),
            RecipePart("mixed_salad", 40, 0, 150, 10, "veg", False),
            RecipePart("olive_oil", 6, 0, 25, 1, "oil", False),
            RecipePart("salt", 1.0, 0, 3, 0.2, "spice", False),
        ),
    ),
    "dal_rice": MealRecipe(
        "dal_rice",
        "Dal & Rice — customize",
        "Dial dal quantity, rice, tadka oil, and salt.",
        (
            RecipePart("sambar_dal", 200, 80, 400, 10, "dal", True, "Dal portion"),
            RecipePart("white_rice", 180, 60, 350, 10, "base", True),
            RecipePart("cooking_oil", 8, 0, 30, 1, "oil", True, "Tadka / tempering oil"),
            RecipePart("salt", 1.4, 0, 4, 0.2, "spice", False),
        ),
    ),
    "paneer_tikka": MealRecipe(
        "paneer_tikka",
        "Paneer Tikka — customize",
        "Paneer weight, marinade, oil, and salad.",
        (
            RecipePart("paneer", 150, 60, 280, 10, "protein", True),
            RecipePart("tikka_marinade", 25, 5, 50, 5, "spice", True),
            RecipePart("cooking_oil", 15, 0, 40, 1, "oil", True, "Grill / pan oil"),
            RecipePart("mixed_salad", 60, 0, 150, 10, "veg", False),
            RecipePart("salt", 0.8, 0, 3, 0.2, "spice", False),
        ),
    ),
    "fruit_smoothie": MealRecipe(
        "fruit_smoothie",
        "Berry Smoothie — customize",
        "Fruit, milk, and added sweetener.",
        (
            RecipePart("berry_blend", 180, 60, 350, 10, "fruit", True),
            RecipePart("milk", 150, 0, 350, 10, "base", False),
            RecipePart("greek_yogurt", 40, 0, 150, 10, "base", False),
            RecipePart("honey", 10, 0, 35, 2, "sweetener", False),
        ),
    ),
    "mixed_nuts": MealRecipe(
        "mixed_nuts",
        "Mixed Nuts — customize",
        "Handful size and optional salt.",
        (
            RecipePart("mixed_nuts", 30, 10, 80, 5, "base", True),
            RecipePart("salt", 0.2, 0, 2, 0.1, "spice", False),
        ),
    ),
    "burger_fries": MealRecipe(
        "burger_fries",
        "Burger & Fries — customize",
        "Patty, bun, cheese, fries, and oil/salt.",
        (
            RecipePart("burger_bun", 1, 1, 2, 1, "base", True),
            RecipePart("beef_patty", 120, 60, 220, 10, "protein", True),
            RecipePart("cheese_slice", 1, 0, 3, 1, "topping", False),
            RecipePart("potato_fries", 120, 0, 250, 10, "side", True),
            RecipePart("cooking_oil", 20, 0, 50, 2, "oil", True, "Fryer / griddle oil absorbed"),
            RecipePart("salt", 2.0, 0, 5, 0.2, "spice", False),
        ),
    ),
    "soda_can": MealRecipe(
        "soda_can",
        "Sweetened Soda — customize",
        "Adjust pour size (sugar scales with volume).",
        (
            RecipePart("soda_syrup", 330, 100, 500, 10, "drink", True, "Drink volume in ml"),
        ),
    ),
    "green_salad": MealRecipe(
        "green_salad",
        "Garden Green Salad — customize",
        "Greens volume and dressing oil.",
        (
            RecipePart("mixed_salad", 180, 80, 350, 10, "veg", True),
            RecipePart("olive_oil", 4, 0, 25, 1, "oil", False, "Dressing oil"),
            RecipePart("salt", 0.4, 0, 2, 0.1, "spice", False),
        ),
    ),
    "spinach_omelette": MealRecipe(
        "spinach_omelette",
        "Spinach Omelette — customize",
        "Eggs, spinach, and pan oil.",
        (
            RecipePart("egg", 2, 1, 4, 1, "protein", True),
            RecipePart("spinach", 60, 0, 150, 10, "veg", True),
            RecipePart("cooking_oil", 10, 0, 30, 1, "oil", True),
            RecipePart("salt", 0.8, 0, 3, 0.2, "spice", False),
        ),
    ),
    "chia_pudding": MealRecipe(
        "chia_pudding",
        "Chia Pudding — customize",
        "Chia, milk, and sweetener.",
        (
            RecipePart("chia_seeds", 30, 15, 50, 5, "base", True),
            RecipePart("plant_milk", 200, 100, 350, 10, "base", True),
            RecipePart("berries", 40, 0, 120, 10, "topping", False),
            RecipePart("honey", 8, 0, 25, 2, "sweetener", False),
        ),
    ),
}


def get_recipe(food_id: str) -> Optional[MealRecipe]:
    return MEAL_RECIPES.get(food_id)


def default_amounts(food_id: str) -> dict[str, float]:
    recipe = get_recipe(food_id)
    if not recipe:
        return {}
    return {p.ingredient_id: p.default_amount for p in recipe.parts}


def recipe_payload(food_id: str) -> Optional[dict]:
    recipe = get_recipe(food_id)
    if not recipe:
        return None
    parts = []
    for p in recipe.parts:
        ing = get_ingredient(p.ingredient_id)
        if not ing:
            continue
        parts.append(
            {
                "ingredient_id": p.ingredient_id,
                "name": ing.name,
                "unit": ing.unit,
                "unit_label": ing.unit_label,
                "role": p.role,
                "required": p.required,
                "hint": p.hint,
                "default_amount": p.default_amount,
                "min_amount": p.min_amount,
                "max_amount": p.max_amount,
                "step": p.step,
                "per_unit": {
                    "calories": ing.calories,
                    "protein_g": ing.protein_g,
                    "carbs_g": ing.carbs_g,
                    "fat_g": ing.fat_g,
                    "fiber_g": ing.fiber_g,
                    "sugar_g": ing.sugar_g,
                    "sodium_mg": ing.sodium_mg,
                },
                "flags": {
                    "oil": ing.counts_as_oil,
                    "added_sugar": ing.counts_as_added_sugar,
                    "salt": ing.counts_as_salt,
                },
            }
        )
    return {
        "food_id": recipe.food_id,
        "title": recipe.title,
        "description": recipe.description,
        "parts": parts,
    }
