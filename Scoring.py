"""Dual scoring: nutrient density + sustainability."""

from __future__ import annotations

from Food import Food
from Models import DualScore, NutrientBreakdown


def _label(score: int) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Strong"
    if score >= 55:
        return "Fair"
    if score >= 40:
        return "Weak"
    return "Poor"


def _grade(combined: int) -> str:
    if combined >= 85:
        return "A"
    if combined >= 70:
        return "B"
    if combined >= 55:
        return "C"
    if combined >= 40:
        return "D"
    return "E"


class DualScorer:
    """
    Sustainability + nutrient density score (dual scoring system).

    Nutrient density rewards protein, fiber, and micronutrient proxies while
    penalizing empty calories, sugar, and sodium.
    Sustainability rewards plant-forward meals and lower carbon / water use.
    """

    def score(self, food: Food, nutrients: NutrientBreakdown, servings: float = 1.0) -> DualScore:
        s = max(float(servings), 0.01)
        cal = max(nutrients.calories, 1.0)

        # --- Nutrient density (0–100) ---
        protein_density = (nutrients.protein_g / cal) * 100  # g per 100 kcal
        fiber_density = (nutrients.fiber_g / cal) * 100
        sugar_penalty = min(35, (nutrients.sugar_g / cal) * 180)
        sodium_penalty = min(25, (nutrients.sodium_mg / cal) * 8)
        empty_penalty = 18 if nutrients.protein_g < 3 and nutrients.fiber_g < 2 and cal > 100 else 0

        nutrient = food.nutrient_density
        nutrient += min(12, protein_density * 1.8)
        nutrient += min(10, fiber_density * 4)
        nutrient -= sugar_penalty * 0.35
        nutrient -= sodium_penalty * 0.35
        nutrient -= empty_penalty
        nutrient = int(max(0, min(100, round(nutrient))))

        # --- Sustainability (0–100) ---
        sustain = food.sustainability
        if food.plant_forward:
            sustain += 6
        carbon = food.carbon_kg * s
        water = food.water_liters * s
        sustain -= min(25, carbon * 5)
        sustain -= min(15, water / 40)
        if "fried" in food.tags or "indulgent" in food.tags:
            sustain -= 8
        sustain = int(max(0, min(100, round(sustain))))

        combined = int(round(0.55 * nutrient + 0.45 * sustain))

        highlights: list[str] = []
        concerns: list[str] = []

        if nutrient >= 75:
            highlights.append("High nutrient density — strong protein/fiber return per calorie.")
        if sustain >= 75:
            highlights.append("Planet-friendlier choice with lower estimated footprint.")
        if food.plant_forward:
            highlights.append("Plant-forward plate supports the sustainability score.")
        if nutrients.fiber_g >= 8:
            highlights.append("Solid fiber portion for satiety and gut health.")

        if nutrient < 45:
            concerns.append("Low nutrient density — limited protein/fiber for the calories.")
        if sustain < 45:
            concerns.append("Higher environmental cost (carbon and/or water intensity).")
        if nutrients.sugar_g >= 20:
            concerns.append("Sugar load pulls the nutrient-density score down.")
        if nutrients.sodium_mg >= 800:
            concerns.append("Sodium is elevated for a single serving.")

        return DualScore(
            nutrient_density=nutrient,
            sustainability=sustain,
            combined=combined,
            grade=_grade(combined),
            nutrient_label=_label(nutrient),
            sustainability_label=_label(sustain),
            carbon_kg=carbon,
            water_liters=water,
            highlights=highlights,
            concerns=concerns,
        )
