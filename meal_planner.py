"""Small, explicitly illustrative meal catalog and target-aware planner."""
from __future__ import annotations

import math
import re

KEYS = ("calories", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g", "sodium_mg")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
SLOTS = ("Breakfast", "Lunch", "Dinner", "Snack")
META = {
    "masala_dosa": ("vegetarian", ("Breakfast", "Lunch"), "dosa potato sambar"),
    "dal_rice": ("vegetarian", ("Lunch", "Dinner"), "dal lentils rice"),
    "idli_sambar": ("vegetarian", ("Breakfast", "Lunch"), "idli sambar"),
    "quinoa_bowl": ("vegetarian", ("Lunch", "Dinner"), "quinoa vegetables"),
    "chicken_salad": ("non_vegetarian", ("Lunch", "Dinner"), "chicken salad protein"),
    "oats_bowl": ("vegetarian", ("Breakfast", "Snack"), "oats berries breakfast"),
}
# Approximate example servings. Recipes and commercial products vary.
EXTRAS = {
    "yogurt": ("Greek yogurt and berries", "vegetarian", ("Breakfast", "Snack"), "yogurt fruit protein", (210, 20, 25, 4, 3, 17, 90)),
    "eggs_toast": ("Eggs and toast", "eggetarian", ("Breakfast", "Snack"), "eggs bread protein", (320, 19, 28, 15, 4, 4, 320)),
    "chickpea": ("Chickpea vegetable bowl", "vegetarian", ("Lunch", "Dinner", "Snack"), "chickpeas salad vegetables protein", (360, 17, 51, 10, 13, 8, 310)),
    "tofu": ("Tofu and vegetable rice", "vegetarian", ("Lunch", "Dinner"), "tofu soy rice vegetables protein", (420, 23, 49, 15, 6, 6, 380)),
    "paneer": ("Paneer and vegetable bowl", "vegetarian", ("Lunch", "Dinner"), "paneer cheese vegetables protein", (440, 22, 29, 27, 5, 7, 480)),
    "chicken_rice": ("Chicken and rice bowl", "non_vegetarian", ("Lunch", "Dinner"), "chicken rice protein", (490, 39, 52, 13, 4, 4, 450)),
    "nuts": ("Fruit and nuts", "vegetarian", ("Snack",), "fruit nuts apple almonds", (210, 6, 23, 12, 5, 16, 5)),
}


def catalog_entries(catalog: dict) -> list[dict]:
    entries = []
    for key, food in catalog.items():
        diet, slots, tags = META.get(key, ("unknown", (), ""))
        entries.append({"id": key, "name": food["name"], "diet": diet, "slots": slots,
                        "tags": tags, "nutrition": food["nutrition"]})
    for key, (name, diet, slots, tags, values) in EXTRAS.items():
        entries.append({"id": key, "name": name, "diet": diet, "slots": slots,
                        "tags": tags, "nutrition": dict(zip(KEYS, values))})
    return entries


def terms(value: str) -> list[str]:
    return [s.strip().lower() for s in re.split(r"[,;\n]+", str(value or "")) if s.strip()]


def matches(entry: dict, term: str) -> bool:
    text = (entry["name"] + " " + entry["tags"]).lower()
    if term in {"high protein", "protein"}:
        return entry["nutrition"]["protein_g"] >= 18
    if term in {"high fiber", "fiber"}:
        return entry["nutrition"]["fiber_g"] >= 5
    return bool(re.search(r"\b" + re.escape(term) + r"s?\b", text))


def eligible(entry: dict, diet: str, avoid: list[str]) -> bool:
    if diet == "vegetarian" and entry["diet"] != "vegetarian":
        return False
    return not any(matches(entry, term) for term in avoid)


def live_personalized(catalog: dict, goal: str, diet: str, nutrients: dict) -> dict:
    goal = goal if goal in {"balanced", "weight_loss", "muscle", "pregnancy", "diabetes", "planet"} else "balanced"
    entries = [e for e in catalog_entries(catalog) if eligible(e, diet, [])]
    def rank(e):
        n = e["nutrition"]
        if goal == "muscle":
            return n["protein_g"] / n["calories"]
        if goal in {"weight_loss", "diabetes"}:
            return (n["fiber_g"] + n["protein_g"] / 5) / n["calories"]
        if (nutrients.get("carbs_g") or 0) > 60:
            return n["protein_g"] + n["fiber_g"] - n["carbs_g"] / 3
        return n["protein_g"] / 5 + n["fiber_g"]
    entries.sort(key=rank, reverse=True)
    # Only entries in the existing selectable catalog can be opened by the UI.
    picks = [{"food_id": e["id"], "name": e["name"], "category": "Example catalog",
              "calories": e["nutrition"]["calories"], "match_score": None,
              "why": "Illustrative option ranked by your goal and dietary style."}
             for e in entries if e["id"] in catalog][:4]
    focus = ["Include a variety of protein sources and vegetables.",
             "Use your own daily targets in the weekly planner."]
    if (nutrients.get("carbs_g") or 0) > 60:
        focus.insert(0, "This meal is carbohydrate-rich. Consider vegetables and protein in your next meal.")
    if goal == "muscle":
        focus.insert(0, "Spread protein across meals.")
    if goal in {"weight_loss", "diabetes"}:
        focus.insert(0, "Review portions against your personal targets.")
    return {"goal": goal, "headline": f"Meal suggestions for {goal.replace('_', ' ')}",
            "daily_focus": focus,
            "meal_ideas": [{"meal": slot, "idea": next((e["name"] for e in entries if slot in e["slots"]), "Choose a suitable meal")}
                           for slot in SLOTS[:3]],
            "avoid": ["Use clinician advice for medical or pregnancy-specific targets."],
            "next_meal_picks": picks}


def make_weekly_plan(payload: dict, catalog: dict) -> dict:
    start = payload.get("start_day", "Monday")
    end = payload.get("end_day", "Sunday")
    start = start if start in DAYS else "Monday"
    end = end if end in DAYS else "Sunday"
    indices = []
    i = DAYS.index(start)
    while True:
        indices.append(i)
        if DAYS[i] == end:
            break
        i = (i + 1) % 7
    defaults = {"calories": 1900, "protein_g": 130, "carbs_g": 180, "fat_g": 55,
                "fiber_g": 30, "sugar_limit_g": 30, "sodium_limit_mg": 2000, "water_liters": 2.5}
    targets = {}
    for key, default in defaults.items():
        try:
            value = float(payload.get(key, default))
        except (ValueError, TypeError):
            raise ValueError(f"Invalid target: {key}")
        if not math.isfinite(value) or value < 0 or value > 100000 or (key == "calories" and value < 1):
            raise ValueError(f"Invalid target: {key}")
        targets[key] = value
    diet = str(payload.get("diet_style", "mix"))
    avoid = terms(payload.get("avoid_foods"))
    preferred = terms(payload.get("focus_foods"))
    entries = [e for e in catalog_entries(catalog) if eligible(e, diet, avoid)]
    slot_entries = []
    warnings = []
    for slot in SLOTS:
        choices = [e for e in entries if slot in e["slots"]]
        requested = terms(payload.get(slot.lower() + "_foods"))
        if requested:
            choices = [e for e in choices if any(matches(e, t) for t in requested)]
        if not choices:
            raise ValueError(f"No catalog meals satisfy the {slot.lower()} choices and exclusions.")
        slot_entries.append(choices)

    def loss(totals, fraction):
        score = 0.0
        for key, weight in (("calories", 3), ("protein_g", 2), ("carbs_g", 1), ("fat_g", 1)):
            target = targets[key] * fraction
            score += weight * ((totals[key] - target) / max(target, 1)) ** 2
        fiber = targets["fiber_g"] * fraction
        score += max(0, fiber - totals["fiber_g"]) / max(fiber, 1)
        for key, limit in (("sugar_g", "sugar_limit_g"), ("sodium_mg", "sodium_limit_mg")):
            cap = targets[limit] * fraction
            score += max(0, totals[key] - cap) / max(cap, 1)
        return score

    days = []
    for day_index in indices:
        beam = [(0.0, [], {k: 0.0 for k in KEYS}, 0.0)]
        for slot_index, choices in enumerate(slot_entries):
            expanded = []
            for _, selected, totals, penalty in beam:
                for entry in choices:
                    repeat = 0.6 if any(m["id"] == entry["id"] for m in selected) else 0
                    pref = -0.025 if any(matches(entry, t) for t in preferred) else 0
                    # Rotate equivalent suggestions across days.
                    rotation = 0.001 * ((entries.index(entry) + day_index + slot_index) % max(len(entries), 1))
                    for portion in (0.5, 0.75, 1, 1.25, 1.5, 2):
                        values = {k: entry["nutrition"][k] * portion for k in KEYS}
                        new_totals = {k: totals[k] + values[k] for k in KEYS}
                        new_penalty = penalty + repeat + pref + rotation + 0.05 * abs(portion - 1)
                        meal = {"id": entry["id"], "meal": SLOTS[slot_index], "name": entry["name"],
                                "portion": portion, "why": "Illustrative catalog portion.", **values}
                        expanded.append((loss(new_totals, (slot_index + 1) / 4) + new_penalty,
                                         selected + [meal], new_totals, new_penalty))
            expanded.sort(key=lambda x: x[0])
            beam = expanded[:32]
        _, meals, totals, _ = beam[0]
        fit = {}
        for key in KEYS:
            target_key = {"sugar_g": "sugar_limit_g", "sodium_mg": "sodium_limit_mg"}.get(key, key)
            target = targets[target_key]
            actual = round(totals[key], 1)
            if key == "fiber_g":
                status = "on target" if actual >= target else "adjust"
            elif key in {"sugar_g", "sodium_mg"}:
                status = "on target" if actual <= target else "adjust"
            else:
                status = "on target" if abs(actual - target) <= target * .2 else "adjust"
            fit[key] = {"actual": actual, "target": target, "status": status}
        for meal in meals:
            for key in KEYS:
                meal[key] = round(meal[key], 1)
        days.append({"day": DAYS[day_index], "focus": str(payload.get("plan_type", "cut")).replace("_", " "),
                     "totals": {k: round(v, 1) for k, v in totals.items()}, "target_fit": fit,
                     "hydration": f"Water goal: {targets['water_liters']:g} L (adjust to your needs).", "meals": meals})
    return {"label": str(payload.get("plan_type", "cut")).replace("_", " ").title(),
            "user_notes": str(payload.get("notes") or "")[:1000],
            "day_range": {"label": f"{start} to {end}"}, "targets": targets,
            "guidance": "Illustrative catalog plan. Targets may not all be achievable. Free-text notes are not automatically applied.",
            "nutrition_strategy": ["Review target differences for each day.", "Adjust portions to your needs."],
            "nutrient_rotation": [{"nutrient": "Fiber", "target": f">= {targets['fiber_g']:g} g/day",
                                   "food_sources": "lentils, vegetables, oats"},
                                  {"nutrient": "Protein", "target": f"~ {targets['protein_g']:g} g/day",
                                   "food_sources": "tofu, yogurt, chicken, lentils"}], "days": days}
