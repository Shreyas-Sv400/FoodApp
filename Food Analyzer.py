"""
Food Image Analysis Service
- Sends image to GPT-4 Vision (or Gemini) for food identification
- Returns structured macro data
"""
import base64
import json
from pathlib import Path
from typing import Optional

import httpx
from openai import AsyncOpenAI

from app.core.config import settings

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


ANALYSIS_PROMPT = """
You are a certified nutritionist and food scientist. Analyze this food image precisely.

Return ONLY valid JSON in this exact structure (no markdown):
{
  "food_items": [
    {
      "name": "string",
      "portion_description": "string",
      "grams": float,
      "calories": float,
      "protein_g": float,
      "carbs_g": float,
      "fat_g": float,
      "fiber_g": float,
      "sugar_g": float,
      "sodium_mg": float
    }
  ],
  "cooking_method": "string",
  "visible_oil_usage": "none|light|moderate|heavy",
  "confidence": "low|medium|high",
  "notes": "string"
}

Be accurate with portion sizes. If multiple items are visible, list each separately.
"""

HIDDEN_MACRO_PROMPT = """
You are analyzing hidden/invisible macronutrients that are not visible in the food image.

Given these identified food items: {food_items}
Cooking method: {cooking_method}
Visible oil usage: {visible_oil_usage}

Estimate hidden macros that are commonly added but invisible:
- Cooking oils absorbed
- Added sugars in sauces/marinades
- Salt in cooking water, seasoning, sauces

Return ONLY valid JSON:
{{
  "estimated_oil_g": float,
  "estimated_sugar_g": float,
  "estimated_salt_mg": float,
  "confidence": "low|medium|high",
  "notes": "explanation of what you estimated and why"
}}
"""


async def analyze_food_image(image_bytes: bytes, mime_type: str = "image/jpeg") -> dict:
    """
    Send image to GPT-4 Vision and extract food + macro data.
    Returns parsed nutrition dict.
    """
    b64_image = base64.b64encode(image_bytes).decode("utf-8")

    response = await client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1500,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{b64_image}",
                            "detail": "high"
                        }
                    },
                    {"type": "text", "text": ANALYSIS_PROMPT}
                ]
            }
        ]
    )

    raw_text = response.choices[0].message.content.strip()

    # Strip any accidental markdown fences
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]

    return json.loads(raw_text)


async def detect_hidden_macros(analysis_result: dict) -> dict:
    """
    Second AI call: estimate hidden oil, sugar, salt based on cooking context.
    """
    prompt = HIDDEN_MACRO_PROMPT.format(
        food_items=json.dumps(analysis_result.get("food_items", [])),
        cooking_method=analysis_result.get("cooking_method", "unknown"),
        visible_oil_usage=analysis_result.get("visible_oil_usage", "unknown")
    )

    response = await client.chat.completions.create(
        model="gpt-4o",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    return json.loads(raw)


async def analyze_text_description(description: str) -> dict:
    """
    Fallback: analyze food from text description (no image).
    """
    response = await client.chat.completions.create(
        model="gpt-4o",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"Analyze nutritional content of: {description}\n\n{ANALYSIS_PROMPT}"
            }
        ]
    )
    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw)