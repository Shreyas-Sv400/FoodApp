"""Nutrition Adviser — pregnancy, diabetes, and personalized suggestions."""

from __future__ import annotations

from Food import FOOD_CATALOG, Food
from Models import (
    ConditionGuidance,
    NutrientBreakdown,
    PersonalizedPlan,
    ProfileGoal,
)


NON_VEGETARIAN_MARKERS = {"non_vegetarian", "meat", "fish", "chicken", "egg"}


def is_non_vegetarian(item: Food) -> bool:
    hay = {item.id, *item.tags, *item.vision_keywords}
    return bool(hay & NON_VEGETARIAN_MARKERS)


class NutritionAdviser:
    """Condition-aware guidance and personalized next-meal suggestions."""

    def pregnancy_guidance(self, food: Food, nutrients: NutrientBreakdown) -> ConditionGuidance:
        score = int(food.pregnancy_boost)
        bullets: list[str] = []
        swaps: list[str] = []

        if food.pregnancy_boost >= 80:
            fit = "excellent"
            bullets.append("Strong pregnancy nutrient profile (iron, folate, protein, or omega-3 proxies).")
        elif food.pregnancy_boost >= 60:
            fit = "good"
            bullets.append("Generally supportive — pair with iron/folate-rich sides if this is a main meal.")
        elif food.pregnancy_boost >= 40:
            fit = "caution"
            bullets.append("OK occasionally; not a primary pregnancy nutrient source.")
        else:
            fit = "avoid"
            bullets.append("Low pregnancy nutrient value — prefer denser meals most days.")

        if nutrients.protein_g >= 20:
            bullets.append(f"Protein ~{nutrients.protein_g:.0f}g helps meet elevated pregnancy needs.")
        elif nutrients.protein_g < 10 and food.category != "Drink":
            bullets.append("Protein is light — add yogurt, dal, eggs, or legumes.")
            swaps.append("Add a protein side (dal, eggs, Greek yogurt).")

        if nutrients.sodium_mg >= 900:
            bullets.append("Sodium is high — watch swelling and blood-pressure guidance from your clinician.")
            score -= 10
            fit = "caution" if fit == "excellent" else fit

        if "sugary" in food.tags or nutrients.sugar_g >= 25:
            bullets.append("High sugar — limit liquid calories during pregnancy.")
            swaps.append("Swap soda/juice for water, milk, or unsweetened yogurt drinks.")
            score -= 15
            fit = "avoid"

        if food.id == "salmon_rice":
            bullets.append("Omega-3 rich fish is helpful — follow local guidance on fish frequency.")
        if "iron" in food.tags:
            bullets.append("Iron-supporting choice — pair with vitamin C (citrus, tomato) for absorption.")

        if fit in {"caution", "avoid"}:
            swaps.extend(
                [
                    "Quinoa Buddha Bowl",
                    "Spinach Omelette",
                    "Dal & Rice",
                ]
            )

        score = max(0, min(100, score))
        return ConditionGuidance(
            title="Pregnancy nutrition",
            fit=fit,
            score=score,
            bullets=bullets,
            swaps=list(dict.fromkeys(swaps))[:4],
        )

    def diabetes_guidance(self, food: Food, nutrients: NutrientBreakdown) -> ConditionGuidance:
        # Lower glycemic load + fiber/protein = better
        score = int(100 - food.glycemic_load * 0.7)
        if nutrients.fiber_g >= 6:
            score += 8
        if nutrients.protein_g >= 20:
            score += 6
        if nutrients.sugar_g >= 20:
            score -= 20
        if nutrients.carbs_g >= 60 and nutrients.fiber_g < 5:
            score -= 12
        score = max(0, min(100, score))

        bullets: list[str] = []
        swaps: list[str] = []

        if score >= 75:
            fit = "excellent"
            bullets.append("Diabetes-friendlier pattern: controlled carbs with protein/fiber support.")
        elif score >= 55:
            fit = "good"
            bullets.append("Usable in a diabetes-friendly plate if portions stay measured.")
        elif score >= 35:
            fit = "caution"
            bullets.append("Carb/sugar load may spike glucose — pair carefully or reduce portion.")
        else:
            fit = "avoid"
            bullets.append("High glycemic impact for most diabetes meal plans.")

        bullets.append(
            f"Estimated glycemic load proxy: {food.glycemic_load:.0f}/100 · "
            f"carbs {nutrients.carbs_g:.0f}g · sugar {nutrients.sugar_g:.0f}g · fiber {nutrients.fiber_g:.0f}g."
        )

        if nutrients.sugar_g >= 15:
            swaps.append("Choose unsweetened versions; skip sugary drinks.")
        if food.glycemic_load >= 60:
            swaps.append("Prefer grilled protein + non-starchy veg over refined carbs.")
        if fit in {"caution", "avoid"}:
            swaps.extend(["Grilled Chicken Salad", "Spinach Omelette", "Mixed Nuts", "Garden Green Salad"])

        return ConditionGuidance(
            title="Diabetes-friendly fit",
            fit=fit,
            score=score,
            bullets=bullets,
            swaps=list(dict.fromkeys(swaps))[:4],
        )

    def personalize(
        self,
        food: Food,
        nutrients: NutrientBreakdown,
        goal: ProfileGoal = "balanced",
        diet_style: str = "mix",
    ) -> PersonalizedPlan:
        focus: list[str]
        avoid: list[str]
        ideas: list[dict[str, str]]

        if goal == "pregnancy":
            headline = "Build plates around folate, iron, protein, and safe omega-3s."
            focus = [
                "Prioritize eggs, dal, greens, yogurt, and approved fish.",
                "Keep ultra-processed sugary drinks rare.",
                "Pair iron-rich foods with vitamin C.",
            ]
            avoid = ["High-sugar sodas", "Deep-fried takeout as a daily default", "Very high-sodium restaurant meals"]
            ideas = [
                {"meal": "Breakfast", "idea": "Spinach omelette + fruit"},
                {"meal": "Lunch", "idea": "Dal & rice with salad"},
                {"meal": "Dinner", "idea": "Salmon & brown rice (per fish guidance)"},
            ]
        elif goal == "diabetes":
            headline = "Anchor every meal with protein + fiber; watch liquid sugar."
            focus = [
                "Fill half the plate with non-starchy vegetables.",
                "Choose lower glycemic mains and measured starch portions.",
                "Add a walking snack like nuts instead of sweet drinks.",
            ]
            avoid = ["Sweetened soda", "Large refined-carb meals without protein", "Sugary smoothies as meals"]
            ideas = [
                {"meal": "Breakfast", "idea": "Oat porridge with seeds (watch sweetener)"},
                {"meal": "Lunch", "idea": "Grilled chicken salad"},
                {"meal": "Snack", "idea": "Mixed nuts (handful)"},
            ]
        elif goal == "planet":
            headline = "Lean plant-forward with high nutrient density per footprint."
            focus = [
                "Choose legumes, whole grains, and seasonal vegetables most days.",
                "Treat beef/burger-style meals as occasional.",
                "Reduce food waste with planned leftovers.",
            ]
            avoid = ["Burger & fries as a habit", "Heavy packaging soft drinks"]
            ideas = [
                {"meal": "Lunch", "idea": "Quinoa buddha bowl"},
                {"meal": "Dinner", "idea": "Dal & rice"},
                {"meal": "Snack", "idea": "Chia pudding"},
            ]
        elif goal == "weight_loss":
            headline = "High satiety, controlled calories — protein and fiber first."
            focus = [
                "Keep calorie-dense fried oils visible (hidden oil check).",
                "Volume from salads and broth-based dals.",
                "Swap liquid calories for water or unsweetened drinks.",
            ]
            avoid = ["Burger & fries", "Sweetened soda", "Oil-heavy takeout"]
            ideas = [
                {"meal": "Lunch", "idea": "Garden salad + grilled chicken"},
                {"meal": "Dinner", "idea": "Veggie hummus wrap"},
                {"meal": "Snack", "idea": "Greek yogurt bowl (go easy on honey)"},
            ]
        elif goal == "muscle":
            headline = "Hit protein targets while keeping carbs purposeful."
            focus = [
                "Aim for 25–40g protein at main meals.",
                "Use yogurt, paneer, chicken, fish, or dal as anchors.",
                "Time carbs around training.",
            ]
            avoid = ["Protein-poor sugary snacks as post-workout fuel"]
            ideas = [
                {"meal": "Breakfast", "idea": "Greek yogurt bowl"},
                {"meal": "Lunch", "idea": "Grilled chicken salad"},
                {"meal": "Dinner", "idea": "Paneer tikka plate"},
            ]
        else:
            headline = "Balance macros, hidden oils/sugars, and planet impact."
            focus = [
                "Rotate plant-forward and lean-protein meals.",
                "Scan hidden oil, sugar, and salt before seconds.",
                "Use dual scores to pick everyday vs occasional foods.",
            ]
            avoid = ["Daily sugary drinks", "Back-to-back ultra-fried meals"]
            ideas = [
                {"meal": "Breakfast", "idea": "Oat porridge or avocado toast"},
                {"meal": "Lunch", "idea": "Quinoa bowl or veggie wrap"},
                {"meal": "Dinner", "idea": "Dal & rice or salmon rice"},
            ]

        picks = self._next_meal_picks(goal, diet_style, exclude_id=food.id)
        return PersonalizedPlan(
            goal=goal,
            headline=headline,
            daily_focus=focus,
            meal_ideas=ideas,
            avoid=avoid,
            next_meal_picks=picks,
        )

    def weekly_diet_plan(
        self,
        plan_type: str,
        diet_style: str,
        days: int,
        calories: int,
        protein_g: int,
        carbs_g: int,
        fat_g: int,
        fiber_g: int = 30,
        sugar_limit_g: int = 35,
        sodium_limit_mg: int = 2000,
        water_liters: float = 2.5,
        start_day: str = "Monday",
        end_day: str = "Sunday",
        focus_foods: str = "",
        avoid_foods: str = "",
        meal_preferences: dict[str, str] | None = None,
        notes: str = "",
    ) -> dict:
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        day_names = self._selected_days(day_order, start_day, end_day, days)
        split = {"Breakfast": 0.25, "Lunch": 0.30, "Dinner": 0.30, "Snack": 0.15}
        plan_label = {
            "cut": "Cut",
            "bulk": "Bulk",
            "weight_loss": "Weight loss",
        }.get(plan_type, "Weight loss")

        food_cycles = {
            "cut": {
                "Breakfast": ["spinach_omelette", "greek_yogurt_bowl", "oat_porridge"],
                "Lunch": ["grilled_chicken_salad", "quinoa_buddha_bowl", "dal_rice"],
                "Dinner": ["salmon_rice", "paneer_tikka", "dal_rice"],
                "Snack": ["mixed_nuts", "green_salad", "chia_pudding"],
            },
            "bulk": {
                "Breakfast": ["oat_porridge", "greek_yogurt_bowl", "spinach_omelette"],
                "Lunch": ["dal_rice", "quinoa_buddha_bowl", "grilled_chicken_salad"],
                "Dinner": ["paneer_tikka", "salmon_rice", "dal_rice"],
                "Snack": ["fruit_smoothie", "mixed_nuts", "chia_pudding"],
            },
            "weight_loss": {
                "Breakfast": ["spinach_omelette", "oat_porridge", "greek_yogurt_bowl"],
                "Lunch": ["green_salad", "grilled_chicken_salad", "veggie_wrap"],
                "Dinner": ["dal_rice", "salmon_rice", "quinoa_buddha_bowl"],
                "Snack": ["green_salad", "mixed_nuts", "chia_pudding"],
            },
        }

        guidance = {
            "cut": "Higher protein, controlled carbs, and lighter oil so fat loss protects muscle.",
            "bulk": "Higher calories with protein plus useful carbs for training and recovery.",
            "weight_loss": "Lower calorie density with fiber, protein, and measured hidden oil/sugar.",
        }.get(plan_type, "Lower calorie density with fiber, protein, and measured hidden oil/sugar.")

        targets = {
            "calories": calories,
            "protein_g": protein_g,
            "carbs_g": carbs_g,
            "fat_g": fat_g,
            "fiber_g": fiber_g,
            "sugar_limit_g": sugar_limit_g,
            "sodium_limit_mg": sodium_limit_mg,
            "water_liters": water_liters,
        }
        selected_days = []
        candidates = self._foods_for_style(diet_style, avoid_foods)
        min_portion, max_portion = (0.9, 2.2) if plan_type == "bulk" else (0.55, 1.55)
        meal_preferences = meal_preferences or {}

        for index, day in enumerate(day_names):
            meals = []
            totals = {
                "calories": 0.0,
                "protein_g": 0.0,
                "carbs_g": 0.0,
                "fat_g": 0.0,
                "fiber_g": 0.0,
                "sugar_g": 0.0,
                "sodium_mg": 0.0,
            }
            for meal_name, ratio in split.items():
                food = self._pick_plan_food(
                    candidates,
                    food_cycles.get(plan_type, food_cycles["weight_loss"])[meal_name],
                    index,
                    meal_preferences.get(meal_name) or focus_foods,
                )
                target_kcal = calories * ratio
                portion = min(max_portion, max(min_portion, target_kcal / max(food.calories, 1)))
                meal = {
                    "meal": meal_name,
                    "food_id": food.id,
                    "name": food.name,
                    "portion": round(portion, 2),
                    "calories": round(food.calories * portion),
                    "protein_g": round(food.protein_g * portion, 1),
                    "carbs_g": round(food.carbs_g * portion, 1),
                    "fat_g": round(food.fat_g * portion, 1),
                    "fiber_g": round(food.fiber_g * portion, 1),
                    "sugar_g": round(food.sugar_g * portion, 1),
                    "sodium_mg": round(food.sodium_mg * portion),
                    "why": self._plan_reason(food, plan_type),
                }
                meals.append(meal)
                for key in totals:
                    totals[key] += meal[key]

            selected_days.append(
                {
                    "day": day,
                    "focus": self._day_focus(plan_type, index),
                    "meals": meals,
                    "totals": {key: round(value, 1) for key, value in totals.items()},
                    "target_fit": self._target_fit(totals, targets),
                    "hydration": self._hydration_note(water_liters, plan_type),
                }
            )

        return {
            "plan_type": plan_type,
            "label": plan_label,
            "diet_style": diet_style,
            "guidance": guidance,
            "targets": targets,
            "day_range": {
                "start": day_names[0],
                "end": day_names[-1],
                "count": len(day_names),
                "label": day_names[0] if len(day_names) == 1 else f"{day_names[0]} to {day_names[-1]}",
            },
            "manual": {
                "preferred": focus_foods.strip(),
                "avoid": avoid_foods.strip(),
                "breakfast": meal_preferences.get("Breakfast", "").strip(),
                "lunch": meal_preferences.get("Lunch", "").strip(),
                "dinner": meal_preferences.get("Dinner", "").strip(),
                "snack": meal_preferences.get("Snack", "").strip(),
                "notes": notes.strip(),
            },
            "all_days": day_order,
            "nutrient_rotation": self._nutrient_rotation(plan_type, diet_style),
            "nutrition_strategy": self._nutrition_strategy(plan_type, diet_style, targets, notes),
            "days": selected_days,
        }

    def _target_fit(self, totals: dict[str, float], targets: dict[str, float]) -> dict[str, dict[str, float | str]]:
        checks = {
            "calories": ("target", totals.get("calories", 0), targets.get("calories", 0)),
            "protein_g": ("minimum", totals.get("protein_g", 0), targets.get("protein_g", 0)),
            "carbs_g": ("target", totals.get("carbs_g", 0), targets.get("carbs_g", 0)),
            "fat_g": ("target", totals.get("fat_g", 0), targets.get("fat_g", 0)),
            "fiber_g": ("minimum", totals.get("fiber_g", 0), targets.get("fiber_g", 0)),
            "sugar_g": ("limit", totals.get("sugar_g", 0), targets.get("sugar_limit_g", 0)),
            "sodium_mg": ("limit", totals.get("sodium_mg", 0), targets.get("sodium_limit_mg", 0)),
        }
        out: dict[str, dict[str, float | str]] = {}
        for nutrient, (kind, actual, target) in checks.items():
            target = float(target or 0)
            actual = float(actual or 0)
            if target <= 0 and kind == "limit":
                status = "good" if actual <= 0 else "high"
                out[nutrient] = {
                    "actual": round(actual, 1),
                    "target": 0.0,
                    "status": status,
                }
                continue
            target = max(target, 1.0)
            ratio = actual / target
            if kind == "limit":
                status = "good" if ratio <= 1 else "high"
            elif kind == "minimum":
                status = "good" if ratio >= 0.9 else "low"
            else:
                status = "good" if 0.85 <= ratio <= 1.15 else "low" if ratio < 0.85 else "high"
            out[nutrient] = {
                "actual": round(actual, 1),
                "target": round(target, 1),
                "status": status,
            }
        return out

    def _hydration_note(self, water_liters: float, plan_type: str) -> str:
        base = f"Water target: {water_liters:.1f} L across the day."
        if plan_type == "bulk":
            return f"{base} Add extra fluids around training and higher-carb meals."
        if plan_type == "cut":
            return f"{base} Keep fluids steady to help appetite control."
        return f"{base} Use water or unsweetened drinks instead of sugary beverages."

    def _nutrition_strategy(
        self,
        plan_type: str,
        diet_style: str,
        targets: dict[str, float],
        notes: str,
    ) -> list[str]:
        style_label = {
            "vegetarian": "vegetarian foods only",
            "non_vegetarian": "non-vegetarian foods only",
            "mix": "both vegetarian and non-vegetarian foods",
        }.get(diet_style, "mixed foods")
        strategy = [
            f"Plan uses {style_label}.",
            (
                f"Daily target: {targets['calories']} kcal, protein {targets['protein_g']}g, "
                f"carbs {targets['carbs_g']}g, fat {targets['fat_g']}g."
            ),
            (
                f"Extra nutrient controls: fiber at least {targets['fiber_g']}g, "
                f"sugar up to {targets['sugar_limit_g']}g, sodium up to {targets['sodium_limit_mg']}mg."
            ),
        ]
        if plan_type == "bulk":
            strategy.append("Bulk mode favors larger portions and training-support carbs.")
        elif plan_type == "cut":
            strategy.append("Cut mode favors higher protein density with controlled oils and starches.")
        else:
            strategy.append("Weight-loss mode favors satiety, fiber, and lower calorie density.")
        if notes.strip():
            strategy.append(f"Manual note considered: {notes.strip()}")
        return strategy

    def _selected_days(
        self,
        day_order: list[str],
        start_day: str,
        end_day: str,
        fallback_days: int,
    ) -> list[str]:
        if start_day in day_order and end_day in day_order:
            start = day_order.index(start_day)
            end = day_order.index(end_day)
            if start <= end:
                return day_order[start : end + 1]
            return day_order[start:] + day_order[: end + 1]

        count = max(1, min(7, int(fallback_days or 7)))
        return day_order[:count]

    def _next_meal_picks(
        self,
        goal: ProfileGoal,
        diet_style: str,
        exclude_id: str,
        limit: int = 4,
    ) -> list[dict]:
        style = diet_style.lower()
        ranked: list[tuple[float, Food]] = []

        for item in FOOD_CATALOG:
            if item.id == exclude_id:
                continue
            is_non_veg = is_non_vegetarian(item)
            if style == "vegetarian" and is_non_veg:
                continue
            if style == "non_vegetarian" and not is_non_veg:
                continue

            score = 0.0
            if goal == "pregnancy":
                score = item.pregnancy_boost
            elif goal == "diabetes":
                score = 100 - item.glycemic_load
                if "diabetes-friendly" in item.tags:
                    score += 15
            elif goal == "planet":
                score = item.sustainability + (10 if item.plant_forward else 0)
            elif goal == "weight_loss":
                score = item.nutrient_density - item.calories / 20
            elif goal == "muscle":
                score = item.protein_g * 3 + item.nutrient_density / 5
            else:
                score = 0.55 * item.nutrient_density + 0.45 * item.sustainability

            if "indulgent" in item.tags or "sugary" in item.tags:
                score -= 25
            if style == "non_vegetarian" and is_non_veg and goal in {"balanced", "muscle", "pregnancy", "diabetes"}:
                score += 8
            if style == "mix" and item.plant_forward:
                score += 3
            ranked.append((score, item))

        ranked.sort(key=lambda x: x[0], reverse=True)
        selected = ranked
        if style == "mix":
            selected = []
            seen_ids: set[str] = set()
            vegetarian_ranked = [(score, item) for score, item in ranked if not is_non_vegetarian(item)]
            non_vegetarian_ranked = [(score, item) for score, item in ranked if is_non_vegetarian(item)]
            for bucket in (vegetarian_ranked, non_vegetarian_ranked, ranked):
                for score, item in bucket:
                    if item.id in seen_ids:
                        continue
                    selected.append((score, item))
                    seen_ids.add(item.id)
                    break
            for score, item in ranked:
                if len(selected) >= limit:
                    break
                if item.id not in seen_ids:
                    selected.append((score, item))
                    seen_ids.add(item.id)

        out: list[dict] = []
        for score, item in selected[:limit]:
            out.append(
                {
                    "food_id": item.id,
                    "name": item.name,
                    "category": item.category,
                    "calories": item.calories,
                    "why": self._why(item, goal),
                    "match_score": int(max(0, min(100, round(score)))),
                }
            )
        return out

    def _foods_for_style(self, diet_style: str, avoid_foods: str = "") -> list[Food]:
        style = diet_style.lower()
        avoid_terms = {
            term.strip().lower()
            for term in avoid_foods.replace(";", ",").split(",")
            if term.strip()
        }
        items = []
        for item in FOOD_CATALOG:
            if style == "vegetarian" and is_non_vegetarian(item):
                continue
            if style == "non_vegetarian" and not is_non_vegetarian(item):
                continue
            hay = f"{item.id} {item.name} {' '.join(item.tags)}".lower()
            if avoid_terms and any(term in hay for term in avoid_terms):
                continue
            items.append(item)
        return items or list(FOOD_CATALOG)

    def _pick_plan_food(
        self,
        candidates: list[Food],
        preferred_ids: list[str],
        day_index: int,
        focus_foods: str,
    ) -> Food:
        focus_terms = {
            term.strip().lower()
            for term in focus_foods.replace(";", ",").split(",")
            if term.strip()
        }
        if focus_terms:
            focused = [
                item
                for item in candidates
                if any(term in f"{item.id} {item.name} {' '.join(item.tags)}".lower() for term in focus_terms)
            ]
            if focused:
                return focused[day_index % len(focused)]

        available = [item for item in candidates if item.id in preferred_ids]
        if available:
            desired_id = preferred_ids[day_index % len(preferred_ids)]
            return next((item for item in available if item.id == desired_id), available[day_index % len(available)])
        return candidates[day_index % len(candidates)]

    def _day_focus(self, plan_type: str, index: int) -> str:
        focus = {
            "cut": [
                "Protein anchor + lower oil",
                "Fiber-heavy lunch",
                "Controlled dinner carbs",
                "Light snack day",
                "Higher protein recovery",
                "Flexible balanced day",
                "Prep for next week",
            ],
            "bulk": [
                "Carb-supported training",
                "Protein spread across meals",
                "Higher-calorie dinner",
                "Recovery snack focus",
                "Legume/grain volume",
                "Dense healthy fats",
                "Meal prep refill",
            ],
            "weight_loss": [
                "Low-calorie-density plates",
                "Protein + fiber",
                "Measured starch portions",
                "Hidden oil control",
                "Light dinner",
                "Satisfying snack control",
                "Reset and prep",
            ],
        }
        values = focus.get(plan_type, focus["weight_loss"])
        return values[index % len(values)]

    def _plan_reason(self, item: Food, plan_type: str) -> str:
        if plan_type == "bulk":
            return "Useful calories with protein or carbs for recovery."
        if plan_type == "cut":
            return "Keeps protein/fiber visible while controlling calorie load."
        return "Supports satiety with better nutrient density."

    def _nutrient_rotation(self, plan_type: str, diet_style: str) -> list[dict[str, str]]:
        protein_sources = "dal, paneer, yogurt, chickpeas"
        if diet_style in {"non_vegetarian", "mix"}:
            protein_sources = "eggs, chicken, fish, dal, paneer"
        if plan_type == "bulk":
            return [
                {"nutrient": "Protein", "target": "Muscle repair", "food_sources": protein_sources},
                {"nutrient": "Carbs", "target": "Training energy", "food_sources": "rice, oats, quinoa, dosa batter"},
                {"nutrient": "Healthy fats", "target": "Calorie support", "food_sources": "nuts, avocado, measured oil"},
            ]
        if plan_type == "cut":
            return [
                {"nutrient": "Protein", "target": "Muscle retention", "food_sources": protein_sources},
                {"nutrient": "Fiber", "target": "Fullness", "food_sources": "salads, dal, oats, chia"},
                {"nutrient": "Sodium/oil", "target": "Keep hidden macros controlled", "food_sources": "use salt and oil sliders"},
            ]
        return [
            {"nutrient": "Protein", "target": "Satiety", "food_sources": protein_sources},
            {"nutrient": "Fiber", "target": "Slow digestion", "food_sources": "greens, dal, quinoa, oats"},
            {"nutrient": "Sugar/oil", "target": "Reduce calorie spikes", "food_sources": "limit sweet drinks and frying oil"},
        ]

    def _why(self, item: Food, goal: ProfileGoal) -> str:
        if goal == "pregnancy":
            return "Supports pregnancy nutrient priorities."
        if goal == "diabetes":
            return "Lower glycemic impact with better macro balance."
        if goal == "planet":
            return "Stronger sustainability profile."
        if goal == "weight_loss":
            return "Better satiety-to-calorie tradeoff."
        if goal == "muscle":
            return "Higher protein density for recovery."
        return "Balanced nutrient density and sustainability."
