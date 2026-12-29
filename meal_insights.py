"""Explainable, approximate insights for reviewed meal components."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CARBON_SOURCE = "https://ourworldindata.org/grapher/ghg-per-kg-poore"
WATER_SOURCE = "https://ourworldindata.org/grapher/water-withdrawals-per-kg-poore"


def load_factors(filename: str) -> dict[str, float]:
    with (ROOT / filename).open(encoding="utf-8-sig", newline="") as f:
        return {row["Entity"]: float(row[list(row)[2]]) for row in csv.DictReader(f)}


CARBON = load_factors("food-carbon.csv")
WATER = load_factors("food-water.csv")

# Map only recognizable single commodities. Yield converts cooked edible
# weight to an approximate commodity weight. Mixed recipes remain unmapped.
COMMODITIES = [
    (r"chicken|poultry|turkey", "Poultry Meat", 0.75),
    (r"\brice\b", "Rice", 3.0),
    (r"\beggs?\b", "Eggs", 1.0),
    (r"\btofu\b", "Tofu", 1.0),
    (r"\bpotato(?:es)?\b", "Potatoes", 1.0),
    (r"\btomato(?:es)?\b", "Tomatoes", 1.0),
    (r"\bpeas\b", "Peas", 1.0),
    (r"\b(?:lentils?|chickpeas?|beans|dal)\b", "Other Pulses", 2.5),
    (r"\boats?\b|oatmeal", "Oatmeal", 2.5),
    (r"\bmilk\b", "Milk", 1.0),
    (r"\bcheese\b|paneer", "Cheese", 1.0),
    (r"\bbanana\b", "Bananas", 1.0),
    (r"\bapple\b", "Apples", 1.0),
    (r"\bcarrots?\b|\bbeets?\b", "Root Vegetables", 1.0),
    (r"\bonions?\b|\bleeks?\b", "Onions & Leeks", 1.0),
]
MIXED = re.compile(r"\b(?:with|curry|biryani|pilaf|soup|sauce|salad|sandwich|fried|stew|casserole|dosa|idli|breaded|masala|lasagna)\b")


def commodity(item: dict) -> tuple[str, float] | None:
    description = (item.get("description") or item.get("name") or "").lower()
    if MIXED.search(description):
        return None
    found = [(name, factor) for pattern, name, factor in COMMODITIES if re.search(pattern, description)]
    if len(found) != 1:
        return None
    name, factor = found[0]
    if not re.search(r"cooked|roasted|boiled|steamed|grilled|baked|fried", description):
        factor = 1.0
    return name, factor


def footprint(items: list[dict]) -> dict:
    total_grams = sum(i["grams"] for i in items)
    covered = carbon = water = 0.0
    for item in items:
        match = commodity(item) if item.get("fdc_id") else None
        if not match:
            continue
        name, yield_factor = match
        if name not in CARBON or name not in WATER:
            continue
        kg = item["grams"] / 1000 / yield_factor
        covered += item["grams"]
        carbon += kg * CARBON[name]
        water += kg * WATER[name]
    coverage = covered / total_grams if total_grams else 0
    complete = coverage >= 0.999999 and total_grams > 0
    # This is a display heuristic based on carbon intensity, not a certified
    # sustainability rating. A partial footprint cannot receive a full score.
    intensity = carbon / (covered / 1000) if covered else None
    score = round(100 / (1 + intensity / 5)) if intensity is not None else None
    return {"sustainability": score, "sustainability_label": (
                ("Lower estimated carbon intensity" if score >= 60 else "Higher estimated carbon intensity")
                + ("" if complete else " (partial)") if score is not None else "Unavailable"),
            "carbon_kg": round(carbon, 3) if covered else None,
            "water_liters": round(water, 1) if covered else None,
            "footprint_complete": complete,
            "footprint_coverage": round(coverage * 100),
            "footprint_note": "Global commodity averages with approximate cooking yields. Footprints and carbon scores cover mapped foods only. Mixed dishes and unmapped foods are excluded.",
            "footprint_sources": [CARBON_SOURCE, WATER_SOURCE]}


def nutrient_score(n: dict) -> int | None:
    if not n.get("calories") or any(n.get(k) is None for k in ("protein_g", "fiber_g", "sodium_mg")):
        return None
    scale = 100 / n["calories"]
    return max(0, min(100, round(45 + 30 * min(n["protein_g"] * scale / 8, 1)
                                + 25 * min(n["fiber_g"] * scale / 4, 1)
                                - 15 * min(n["sodium_mg"] * scale / 200, 1))))


def hidden_estimates(items: list[dict], nutrients: dict) -> dict:
    oil = sugar = 0.0
    oil_found = sugar_found = False
    for item in items:
        desc = (item.get("description") or "").lower()
        if re.fullmatch(r"(?:[\w -]+ )?oil(?:,.*)?", desc) and item.get("fdc_id"):
            oil += item["grams"]
            oil_found = True
        if re.fullmatch(r"(?:white |brown |granulated )?sugar(?:,.*)?", desc) and item.get("fdc_id"):
            sugar += item["grams"]
            sugar_found = True
    sodium = nutrients.get("sodium_mg")
    return {"risk_level": "partial estimate", "oil_g": round(oil, 1) if oil_found else None,
            "added_sugar_g": round(sugar, 1) if sugar_found else None,
            "salt_g": round(sodium * 2.54 / 1000, 2) if sodium is not None else None,
            "oil_note": "Only separately identified oil is counted. Oil inside prepared dishes is unknown.",
            "sugar_note": "Only separately identified added sugar is counted. Sugar in sauces may be unknown.",
            "salt_note": "Salt is the sodium-equivalent estimate, including naturally occurring sodium."}


def condition_guidance(n: dict, pregnancy: bool) -> dict:
    if pregnancy:
        bullets = ["Cook poultry and eggs safely and use pasteurized dairy.",
                   "Include a variety of foods for protein and micronutrients."]
        swaps = ["Discuss individual nutrition needs with your prenatal clinician."]
    else:
        bullets = ["Consider pairing carbohydrate foods with non-starchy vegetables and protein.",
                   "Carbohydrate needs vary. A diabetes care team can help set a personal target."]
        swaps = ["Try a smaller starch portion with extra vegetables if that fits your meal plan."]
        if n.get("carbs_g") is not None:
            bullets.insert(0, f"This estimated meal contains {n['carbs_g']:g} g carbohydrate.")
    return {"title": "Pregnancy nutrition" if pregnancy else "Diabetes-friendly fit",
            "fit": "general guidance", "score": None, "bullets": bullets, "swaps": swaps}


def build_insights(items: list[dict], nutrients: dict) -> dict:
    density = nutrient_score(nutrients)
    env = footprint(items)
    combined = round((density + env["sustainability"]) / 2) if density is not None and env["footprint_complete"] else None
    grade = ("A" if combined >= 80 else "B" if combined >= 65 else "C" if combined >= 50 else "D") if combined is not None else None
    dual = {**env, "nutrient_density": density, "nutrient_label": "Heuristic estimate" if density is not None else "Unavailable",
            "combined": combined, "grade": grade,
            "highlights": ["Nutrient score uses protein, fiber and sodium per 100 kcal."],
            "concerns": ["Scores are educational heuristics, not clinical or certified environmental ratings."]}
    return {"hidden": hidden_estimates(items, nutrients), "dual_score": dual,
            "pregnancy": condition_guidance(nutrients, True),
            "diabetes": condition_guidance(nutrients, False)}
