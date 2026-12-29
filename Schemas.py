"""
Pydantic schemas — request bodies + response shapes
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


# ── Auth ─────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserOut(BaseModel):
    id: int
    email: EmailStr
    name: str
    created_at: datetime
    class Config: from_attributes = True


# ── Profile ──────────────────────────────────────────────────────────────────

class ProfileCreate(BaseModel):
    age: int
    weight_kg: float
    height_cm: float
    gender: str
    activity_level: str = "moderate"
    is_pregnant: bool = False
    trimester: Optional[int] = None
    has_diabetes: bool = False
    diabetes_type: Optional[str] = None
    diet_preference: str = "omnivore"
    allergies: List[str] = []
    daily_cal_goal: int = 2000

class ProfileOut(ProfileCreate):
    id: int
    user_id: int
    class Config: from_attributes = True


# ── Food Analysis ─────────────────────────────────────────────────────────────

class FoodItem(BaseModel):
    name: str
    grams: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float

class HiddenMacros(BaseModel):
    estimated_oil_g: float
    estimated_sugar_g: float
    estimated_salt_mg: float
    confidence: str            # low / medium / high
    notes: str

class NutrientScore(BaseModel):
    score: float               # 0–100
    grade: str                 # A / B / C / D / F
    breakdown: dict

class SustainabilityScore(BaseModel):
    score: float               # 0–100
    grade: str
    carbon_footprint_kg: float
    water_usage_litres: float
    land_use_sqm: float
    tips: List[str]

class FoodAnalysisResponse(BaseModel):
    meal_id: int
    food_items: List[FoodItem]
    total_calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float
    sugar_g: float
    sodium_mg: float
    hidden_macros: HiddenMacros
    nutrient_score: NutrientScore
    sustainability_score: SustainabilityScore
    advice: str
    pregnancy_notes: Optional[str] = None
    diabetes_notes: Optional[str] = None

class AnalyzeImageRequest(BaseModel):
    meal_type: str = "meal"     # used when no image; text-based logging
    food_description: Optional[str] = None  # fallback text input


# ── Diet Suggestions ──────────────────────────────────────────────────────────

class DietSuggestionResponse(BaseModel):
    daily_calorie_target: int
    macro_split: dict          # {protein_pct, carbs_pct, fat_pct}
    meal_plan: List[dict]      # [{"meal": "breakfast", "suggestion": "..."}]
    foods_to_prioritize: List[str]
    foods_to_avoid: List[str]
    special_notes: Optional[str] = None