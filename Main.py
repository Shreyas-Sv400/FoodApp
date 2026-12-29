"""FoodSense offline demo API and static website."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"

app = FastAPI(title="FoodSense", description="Offline food analysis demo", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=STATIC), name="static")

# Per 100 g nutrition values. This is demo data, not a medical estimate.
FOODS: dict[str, dict[str, Any]] = {
    "masala_dosa": {
        "name": "Masala Dosa", "category": "South Indian", "serving": "1 plate",
        "nutrition": {"calories": 465, "protein_g": 11, "carbs_g": 72, "fat_g": 14, "fiber_g": 7, "sugar_g": 6, "sodium_mg": 980},
        "recipe": [
            ("dosa_batter", "Dosa batter", 140, 80, 240, "g", "Base", {"calories": 120, "protein_g": 3, "carbs_g": 25, "fat_g": 1, "fiber_g": 2, "sugar_g": 1, "sodium_mg": 350}),
            ("potato_masala", "Potato masala", 120, 0, 240, "g", "Filling", {"calories": 135, "protein_g": 3, "carbs_g": 22, "fat_g": 4, "fiber_g": 3, "sugar_g": 2, "sodium_mg": 360}),
            ("oil", "Cooking oil", 8, 0, 30, "g", "Hidden macro", {"calories": 884, "protein_g": 0, "carbs_g": 0, "fat_g": 100, "fiber_g": 0, "sugar_g": 0, "sodium_mg": 0}),
            ("sambar", "Sambar", 120, 0, 300, "g", "Side", {"calories": 55, "protein_g": 3, "carbs_g": 9, "fat_g": 1, "fiber_g": 3, "sugar_g": 2, "sodium_mg": 300}),
            ("chutney", "Coconut chutney", 30, 0, 100, "g", "Side", {"calories": 230, "protein_g": 4, "carbs_g": 12, "fat_g": 19, "fiber_g": 5, "sugar_g": 3, "sodium_mg": 420}),
        ],
    },
    "dal_rice": {
        "name": "Dal & Rice", "category": "Indian", "serving": "1 bowl",
        "nutrition": {"calories": 430, "protein_g": 16, "carbs_g": 75, "fat_g": 8, "fiber_g": 10, "sugar_g": 4, "sodium_mg": 720},
    },
    "idli_sambar": {
        "name": "Idli & Sambar", "category": "South Indian", "serving": "2 idli + sambar",
        "nutrition": {"calories": 310, "protein_g": 11, "carbs_g": 58, "fat_g": 4, "fiber_g": 7, "sugar_g": 5, "sodium_mg": 760},
    },
    "quinoa_bowl": {
        "name": "Quinoa Bowl", "category": "Plant based", "serving": "1 bowl",
        "nutrition": {"calories": 390, "protein_g": 16, "carbs_g": 59, "fat_g": 11, "fiber_g": 10, "sugar_g": 7, "sodium_mg": 430},
    },
    "chicken_salad": {
        "name": "Chicken Salad", "category": "High protein", "serving": "1 bowl",
        "nutrition": {"calories": 360, "protein_g": 38, "carbs_g": 22, "fat_g": 13, "fiber_g": 7, "sugar_g": 6, "sodium_mg": 590},
    },
    "oats_bowl": {
        "name": "Oats & Berries", "category": "Breakfast", "serving": "1 bowl",
        "nutrition": {"calories": 340, "protein_g": 14, "carbs_g": 55, "fat_g": 9, "fiber_g": 11, "sugar_g": 12, "sodium_mg": 180},
    },
}

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MACROS = ("calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g", "sodium_mg")


def ok(data: Any) -> dict[str, Any]:
    return {"ok": True, "data": data}


def rounded(values: dict[str, float]) -> dict[str, float]:
    return {key: round(value, 1) for key, value in values.items()}


def food_list() -> list[dict[str, Any]]:
    return [
        {"id": key, "name": item["name"], "category": item["category"],
         "serving": item["serving"], "has_recipe": bool(item.get("recipe")),
         **item["nutrition"]}
        for key, item in FOODS.items()
    ]


def recognize_name(hint: str) -> tuple[str, float]:
    text = hint.lower().replace("_", " ").replace("-", " ")
    aliases = {
        "masala_dosa": ("dosa", "masala"),
        "dal_rice": ("dal", "lentil", "rice"),
        "idli_sambar": ("idli", "sambar"),
        "quinoa_bowl": ("quinoa",),
        "chicken_salad": ("chicken", "salad"),
        "oats_bowl": ("oat", "berry", "berries"),
    }
    for food_id, words in aliases.items():
        if any(word in text for word in words):
            return food_id, 0.88
    return "masala_dosa", 0.42


def score_data(n: dict[str, float], food_id: str) -> dict[str, Any]:
    density = max(20, min(96, round(70 + n["fiber_g"] * 1.1 + n["protein_g"] * 0.25 - n["sodium_mg"] / 180)))
    sustainability = 82 if food_id in {"quinoa_bowl", "oats_bowl", "dal_rice", "idli_sambar"} else 62
    combined = round((density + sustainability) / 2)
    grade = "A" if combined >= 80 else "B" if combined >= 68 else "C" if combined >= 55 else "D"
    return {
        "nutrient_density": density, "nutrient_label": "Strong" if density >= 70 else "Moderate",
        "sustainability": sustainability, "sustainability_label": "Lower footprint" if sustainability >= 75 else "Moderate footprint",
        "grade": grade, "combined": combined,
        "carbon_kg": round(0.25 + n["calories"] / 3000, 2),
        "water_liters": round(90 + n["calories"] / 3, 1),
        "highlights": ["Fiber supports fullness and digestion."],
        "concerns": ["Nutrition values are approximate demo estimates."],
    }


def condition(title: str, n: dict[str, float], pregnancy: bool) -> dict[str, Any]:
    score = max(35, min(95, round(78 + n["fiber_g"] - n["sodium_mg"] / 350)))
    if pregnancy:
        return {"title": title, "fit": "good" if score >= 65 else "moderate", "score": score,
                "bullets": ["Choose fully cooked foods and keep portions varied.", "Pair with fruit or vegetables for extra micronutrients."],
                "swaps": ["Choose a lower-salt side if sodium is a concern."]}
    return {"title": title, "fit": "good" if n["fiber_g"] >= 7 and n["sugar_g"] < 15 else "moderate", "score": score,
            "bullets": ["Pair carbohydrates with protein and non-starchy vegetables.", "Use the portion controls to compare meal changes."],
            "swaps": ["Choose more vegetables or lentils and moderate refined starch."]}


def personalized(goal: str, food_id: str) -> dict[str, Any]:
    goal_name = goal.replace("_", " ")
    picks = []
    for key, item in FOODS.items():
        if key == food_id:
            continue
        picks.append({"food_id": key, "name": item["name"], "category": item["category"],
                      "calories": item["nutrition"]["calories"], "match_score": 85 if key in {"dal_rice", "quinoa_bowl"} else 72,
                      "why": "A balanced next-meal option from the offline catalog."})
    return {"goal": goal_name, "headline": f"A practical {goal_name} day built around balanced portions.",
            "daily_focus": ["Include protein and vegetables across meals.", "Drink water regularly and adjust portions to your needs."],
            "meal_ideas": [{"meal": "Breakfast", "idea": "Oats with berries and yogurt"},
                           {"meal": "Lunch", "idea": "Dal, rice, and vegetables"},
                           {"meal": "Dinner", "idea": "A protein source with vegetables"}],
            "avoid": ["Avoid treating these estimates as a medical prescription."],
            "next_meal_picks": picks[:4]}


def analyze(food_id: str, servings: float = 1, goal: str = "balanced",
            ingredients: dict[str, Any] | None = None, vision: dict[str, Any] | None = None) -> dict[str, Any]:
    if food_id not in FOODS:
        raise HTTPException(status_code=404, detail="Food was not found in the demo catalog.")
    servings = max(0.5, min(float(servings or 1), 5))
    food = FOODS[food_id]
    recipe = food.get("recipe")
    amounts_used: dict[str, float] = {}
    lines = []
    totals = {key: 0.0 for key in MACROS}

    if recipe:
        for item_id, name, default, minimum, maximum, unit, role, per100 in recipe:
            amount = float((ingredients or {}).get(item_id, default))
            amount = max(minimum, min(amount, maximum))
            amounts_used[item_id] = amount
            for key in MACROS:
                totals[key] += per100[key] * amount / 100 * servings
            lines.append({"name": name, "amount": round(amount, 1), "unit": unit,
                          "calories": round(per100["calories"] * amount / 100 * servings, 1)})
        parts = []
        for item_id, name, default, minimum, maximum, unit, role, per100 in recipe:
            flags = {"oil": item_id == "oil", "added_sugar": False, "salt": False}
            parts.append({"ingredient_id": item_id, "name": name, "default_amount": default,
                          "min_amount": minimum, "max_amount": maximum, "step": 1 if maximum <= 100 else 5,
                          "unit": unit, "unit_label": f"{name} amount", "hint": role,
                          "role": role, "flags": flags})
        recipe_result = {"title": food["name"], "description": "Adjust ingredient amounts to see an offline estimate update.",
                         "parts": parts}
    else:
        for key in MACROS:
            totals[key] = food["nutrition"][key] * servings
        recipe_result = None

    values = rounded(totals)
    oil = round(amounts_used.get("oil", 0) * servings, 1)
    hidden = {"risk_level": "high" if oil >= 18 else "moderate" if oil >= 8 else "low",
              "oil_g": oil, "added_sugar_g": 0, "salt_g": round(values["sodium_mg"] / 1000, 1),
              "oil_note": "Oil estimate follows the adjustable recipe amount.",
              "sugar_note": "Added sugar is not separately estimated by this offline demo.",
              "salt_note": "Salt is reflected in the sodium estimate."}
    return {"food_id": food_id, "food_name": food["name"], "category": food["category"],
            "serving": food["serving"], "servings": servings, "customized": bool(ingredients),
            "vision": vision, "candidates": [], "nutrients": values,
            "recipe": recipe_result, "amounts_used": amounts_used, "ingredients": lines,
            "hidden": hidden, "dual_score": score_data(values, food_id),
            "pregnancy": condition("Pregnancy nutrition", values, True),
            "diabetes": condition("Diabetes-friendly fit", values, False),
            "personalized": personalized(goal, food_id)}


@app.get("/")
def home() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/health")
@app.get("/api/health")
def health() -> dict[str, Any]:
    return ok({"status": "ok", "service": "FoodSense"})


@app.get("/api/foods")
def get_foods() -> dict[str, Any]:
    return ok(food_list())


@app.post("/api/analyze")
def analyze_food(payload: dict[str, Any]) -> dict[str, Any]:
    return ok(analyze(str(payload.get("food_id", "")),
                      float(payload.get("servings", 1)), str(payload.get("goal", "balanced")),
                      payload.get("ingredients")))


@app.post("/api/recognize")
async def recognize_food(
    file: UploadFile = File(...), hint: str = Form(""), servings: float = Form(1),
    goal: str = Form("balanced"), diet_style: str = Form("mix"),
    food_id: str | None = Form(None), ingredients_json: str | None = Form(None),
) -> dict[str, Any]:
    if file.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(status_code=400, detail="Use a JPG, PNG, or WebP food photo.")
    image = await file.read()
    if len(image) > 8 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image is too large (8 MB maximum).")
    selected, confidence = recognize_name(food_id or hint or file.filename or "")
    try:
        ingredients = json.loads(ingredients_json) if ingredients_json else None
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Ingredient amounts were not valid JSON.")
    result = analyze(food_id or selected, servings, goal, ingredients,
                     {"confidence": confidence, "reason": "Matched the filename or caption to the offline demo catalog."})
    return ok(result)


@app.post("/api/weekly-plan")
def weekly_plan(payload: dict[str, Any]) -> dict[str, Any]:
    start = str(payload.get("start_day", "Monday"))
    end = str(payload.get("end_day", "Sunday"))
    start_i = DAYS.index(start) if start in DAYS else 0
    end_i = DAYS.index(end) if end in DAYS else 6
    indices = []
    i = start_i
    while True:
        indices.append(i)
        if i == end_i:
            break
        i = (i + 1) % 7
    targets = {
        "calories": int(payload.get("calories", 1900)), "protein_g": int(payload.get("protein_g", 130)),
        "carbs_g": int(payload.get("carbs_g", 180)), "fat_g": int(payload.get("fat_g", 55)),
        "fiber_g": int(payload.get("fiber_g", 30)), "sugar_limit_g": int(payload.get("sugar_limit_g", 30)),
        "sodium_limit_mg": int(payload.get("sodium_limit_mg", 2000)),
        "water_liters": float(payload.get("water_liters", 2.5)),
    }
    meal_ids = ["oats_bowl", "dal_rice", "chicken_salad", "quinoa_bowl"]
    days = []
    for offset, day_i in enumerate(indices):
        meals = []
        totals = {key: 0.0 for key in MACROS}
        for meal_name, food_id in zip(("Breakfast", "Lunch", "Dinner", "Snack"),
                                      [meal_ids[(offset + n) % len(meal_ids)] for n in range(4)]):
            food = FOODS[food_id]
            meal = {"meal": meal_name, "name": food["name"], "portion": 1, "why": "Offline catalog suggestion."}
            for key in MACROS:
                meal[key] = food["nutrition"][key]
                totals[key] += meal[key]
            meals.append(meal)
        fit = {}
        for key, target_key in (("calories", "calories"), ("protein_g", "protein_g"),
                                ("carbs_g", "carbs_g"), ("fat_g", "fat_g"), ("fiber_g", "fiber_g")):
            target = targets[target_key]
            actual = round(totals[key], 1)
            fit[key] = {"actual": actual, "target": target,
                        "status": "on target" if abs(actual - target) <= max(10, target * .2) else "adjust"}
        days.append({"day": DAYS[day_i], "focus": str(payload.get("plan_type", "cut")).replace("_", " "),
                     "totals": rounded(totals), "target_fit": fit,
                     "hydration": f"Water goal: {targets['water_liters']} L (adjust to your needs).", "meals": meals})
    return ok({
        "label": str(payload.get("plan_type", "cut")).replace("_", " ").title(),
        "day_range": {"label": f"{DAYS[start_i]} to {DAYS[end_i]}"},
        "targets": targets, "guidance": "Suggestions use a small offline food catalog and are for demonstration.",
        "nutrition_strategy": ["Spread protein through the day.", "Include fiber-rich vegetables or legumes."],
        "nutrient_rotation": [{"nutrient": "Fiber", "target": f">= {targets['fiber_g']} g/day", "food_sources": "oats, lentils, vegetables"},
                              {"nutrient": "Protein", "target": f"~ {targets['protein_g']} g/day", "food_sources": "lentils, yogurt, eggs, chicken"}],
        "days": days,
    })


@app.get("/api/db-status")
def database_status() -> dict[str, Any]:
    return ok({"available": False, "message": "MongoDB is optional; this demo is running in offline mode."})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
