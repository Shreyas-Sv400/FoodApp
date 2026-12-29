import unittest

from fastapi.testclient import TestClient

from Main import FOODS, app, enrich_live
from meal_insights import build_insights, footprint
from meal_planner import make_weekly_plan


class InsightTests(unittest.TestCase):
    def test_live_response_has_all_sections(self):
        result = enrich_live({
            "food_items": [{"fdc_id": 1, "description": "Rice, white, cooked", "grams": 200},
                           {"fdc_id": 2, "description": "Chicken breast, cooked", "grams": 100}],
            "nutrients": {"calories": 450, "protein_g": 32, "carbs_g": 56,
                          "fat_g": 9, "fiber_g": 3, "sugar_g": 1, "sodium_mg": 400},
        }, "weight_loss", "vegetarian")
        for section in ("hidden", "dual_score", "pregnancy", "diabetes", "personalized"):
            self.assertIn(section, result)
        self.assertEqual(result["hidden"]["salt_g"], 1.02)
        self.assertIsNone(result["hidden"]["oil_g"])
        self.assertTrue(result["dual_score"]["footprint_complete"])
        self.assertGreater(result["dual_score"]["carbon_kg"], 0)
        self.assertTrue(all(p["food_id"] != "chicken_salad" for p in result["personalized"]["next_meal_picks"]))

    def test_partial_footprint_is_labeled(self):
        items = [{"fdc_id": 1, "description": "Rice, white, cooked", "grams": 200},
                 {"fdc_id": 2, "description": "Chicken curry", "grams": 100}]
        result = footprint(items)
        self.assertFalse(result["footprint_complete"])
        self.assertEqual(result["footprint_coverage"], 67)
        self.assertIn("partial", result["sustainability_label"])
        insights = build_insights(items, {"calories": None, "protein_g": None})
        self.assertIsNone(insights["dual_score"]["combined"])
        self.assertIsNone(insights["diabetes"]["score"])

    def test_weekly_preferences_and_days(self):
        plan = make_weekly_plan({"start_day": "Saturday", "end_day": "Sunday",
                                 "diet_style": "vegetarian", "avoid_foods": "rice",
                                 "breakfast_foods": "oats"}, FOODS)
        self.assertEqual([d["day"] for d in plan["days"]], ["Saturday", "Sunday"])
        for day in plan["days"]:
            self.assertEqual(day["meals"][0]["name"], "Oats & Berries")
            self.assertFalse(any("chicken" in m["name"].lower() or "rice" in m["name"].lower()
                                 for m in day["meals"]))
            self.assertIn("sodium_mg", day["target_fit"])
            self.assertAlmostEqual(day["totals"]["calories"], sum(m["calories"] for m in day["meals"]), places=1)

    def test_impossible_preferences_return_error(self):
        response = TestClient(app).post("/api/weekly-plan", json={"breakfast_foods": "unavailable food"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
