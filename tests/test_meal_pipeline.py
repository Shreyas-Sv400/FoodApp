import asyncio
import io
import json
import os
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from PIL import Image

from Main import app
from meal_pipeline import (
    Component, PipelineError, calculate_meal, identify_meal, nutrient_values,
    prepare_image, require_keys, search_foods,
)


def png_bytes():
    buffer = io.BytesIO()
    Image.new("RGB", (32, 32), "white").save(buffer, format="PNG")
    return buffer.getvalue()


def food(food_id, description, kcal, protein, carbs, fat):
    values = [(1008, "KCAL", kcal), (1003, "G", protein), (1005, "G", carbs),
              (1004, "G", fat), (1079, "G", 1), (2000, "G", 2), (1093, "MG", 100)]
    return {"fdcId": food_id, "description": description, "dataType": "Foundation",
            "foodNutrients": [{"nutrientId": i, "unitName": u, "value": v} for i, u, v in values]}


RICE = food(1, "Rice, white, cooked, no added fat", 130, 2.7, 28, 0.3)
CURRY = food(2, "Chicken curry", 150, 15, 5, 8)
CURRY_RICE = food(3, "Chicken curry with rice", 170, 10, 25, 5)


class PipelineTests(unittest.TestCase):
    def test_image_validation(self):
        self.assertTrue(prepare_image(png_bytes(), "image/png").startswith("data:image/jpeg;base64,"))
        for data, mime in [(b"not an image", "image/jpeg"), (png_bytes(), "text/plain")]:
            with self.assertRaises(PipelineError) as ctx:
                prepare_image(data, mime)
            self.assertEqual(ctx.exception.status, 400)

    def test_vision_sends_pixels_and_parses_components(self):
        def handler(request):
            body = json.loads(request.content)
            self.assertEqual(request.url.host, "api.groq.com")
            self.assertTrue(body["messages"][0]["content"][1]["image_url"]["url"].startswith("data:image/jpeg;base64,"))
            meal = {"meal_name": "Rice and curry", "components": [
                {"name": "Rice", "search_query": "cooked white rice", "grams": 200},
                {"name": "Curry", "search_query": "chicken curry", "grams": 180}], "notes": "Estimated weights"}
            return httpx.Response(200, json={"choices": [
                {"finish_reason": "stop", "message": {"content": json.dumps(meal)}}]})

        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                return await identify_meal(client, prepare_image(png_bytes(), "image/png"), "test")
        self.assertEqual(len(asyncio.run(run()).components), 2)

    def test_mixed_meal_and_corrected_portions(self):
        def handler(request):
            if request.method == "GET":
                selected = RICE if request.url.path.endswith("/1") else CURRY
                detailed = dict(selected)
                detailed["foodNutrients"] = [
                    {"nutrient": {"id": n["nutrientId"], "unitName": n["unitName"]}, "amount": n["value"]}
                    for n in selected["foodNutrients"]]
                return httpx.Response(200, json=detailed)
            query = json.loads(request.content)["query"]
            return httpx.Response(200, json={"foods": [RICE] if "rice" in query else [CURRY_RICE, CURRY]})

        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                components = [Component(name="Rice", search_query="cooked white rice", grams=200),
                              Component(name="Curry", search_query="chicken curry with gravy", grams=180)]
                first = await calculate_meal(client, components, "test")
                self.assertEqual([i["fdc_id"] for i in first["food_items"]], [1, 2])
                self.assertEqual(first["nutrients"]["calories"], 530)
                self.assertEqual(first["nutrients"]["protein_g"], 32.4)
                corrected = [Component(name="Rice", search_query="cooked white rice", grams=100, fdc_id=1),
                             Component(name="Curry", search_query="chicken curry", grams=180, fdc_id=2)]
                return await calculate_meal(client, corrected, "test")
        self.assertEqual(asyncio.run(run())["nutrients"]["calories"], 400)

    def test_missing_nutrients_stay_unknown(self):
        incomplete = dict(RICE, foodNutrients=RICE["foodNutrients"][:4])
        self.assertIsNone(nutrient_values(incomplete)["fiber_g"])

    def test_no_match_is_an_error(self):
        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(
                lambda request: httpx.Response(200, json={"foods": []})
            )) as client:
                return await search_foods(client, "unknown", "test")
        self.assertEqual(asyncio.run(run()), [])

    def test_unmatched_component_can_be_corrected(self):
        async def run():
            async with httpx.AsyncClient(transport=httpx.MockTransport(
                lambda request: httpx.Response(200, json={"foods": []})
            )) as client:
                return await calculate_meal(client, [
                    Component(name="Unknown curry", search_query="unknown curry", grams=150)
                ], "test")
        result = asyncio.run(run())
        self.assertIsNone(result["nutrients"]["calories"])
        self.assertIsNone(result["food_items"][0]["fdc_id"])

    def test_api_rejects_invalid_photo_and_missing_keys(self):
        client = TestClient(app)
        response = client.post("/api/recognize", files={"file": ("rice.jpg", b"bad", "image/jpeg")})
        self.assertEqual(response.status_code, 400)
        with patch.dict(os.environ, {"GROQ_API_KEY": "", "OPENAI_API_KEY": "", "FDC_API_KEY": ""}):
            response = client.post("/api/recognize", files={"file": ("meal.png", png_bytes(), "image/png")})
        self.assertEqual(response.status_code, 503)

    def test_legacy_groq_key_migration(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "", "OPENAI_API_KEY": "gsk_test", "FDC_API_KEY": "fdc_test"}):
            self.assertEqual(require_keys(), ("gsk_test", "fdc_test"))
        with patch.dict(os.environ, {"GROQ_API_KEY": "", "OPENAI_API_KEY": "sk_test", "FDC_API_KEY": "fdc_test"}):
            with self.assertRaises(PipelineError):
                require_keys()

    def test_catalog_still_works(self):
        response = TestClient(app).post("/api/analyze", json={"food_id": "dal_rice", "servings": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["nutrients"]["calories"], 860)


if __name__ == "__main__":
    unittest.main()
