"""
Food Analysis Router
POST /api/food/analyze — upload image → full nutrition response
POST /api/food/analyze-text — text description fallback
GET  /api/food/history  — user food logs
"""
import io
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.database import get_db
from app.utils.auth import get_current_user
from app.services.food_analyzer import analyze_food_image, detect_hidden_macros, analyze_text_description
from app.services.scoring import calculate_nutrient_score, calculate_sustainability_score
from app.services.nutrition_advisor import get_pregnancy_advice, get_diabetes_advice
from app.models.models import FoodLog, UserProfile
from app.schemas.schemas import FoodAnalysisResponse, AnalyzeImageRequest

router = APIRouter()

ALLOWED_MIME = {"image/jpeg", "image/png", "image/webp", "image/heic"}


async def _build_response(
    analysis: dict,
    hidden: dict,
    profile: Optional[UserProfile],
    db: AsyncSession
) -> dict:
    """Shared logic to build the full analysis response dict."""
    items = analysis.get("food_items", [])

    # Aggregate totals
    totals = {
        "calories": sum(i.get("calories", 0) for i in items),
        "protein_g": sum(i.get("protein_g", 0) for i in items),
        "carbs_g":   sum(i.get("carbs_g",   0) for i in items),
        "fat_g":     sum(i.get("fat_g",     0) for i in items),
        "fiber_g":   sum(i.get("fiber_g",   0) for i in items),
        "sugar_g":   sum(i.get("sugar_g",   0) for i in items),
        "sodium_mg": sum(i.get("sodium_mg", 0) for i in items),
    }

    # Add hidden macros to totals
    totals["fat_g"]     += hidden.get("estimated_oil_g", 0)
    totals["sugar_g"]   += hidden.get("estimated_sugar_g", 0)
    totals["sodium_mg"] += hidden.get("estimated_salt_mg", 0)
    totals["calories"]  += hidden.get("estimated_oil_g", 0) * 9  # 9 kcal/g fat

    # Scores
    nutrient_result = calculate_nutrient_score(**totals)
    sustain_result  = calculate_sustainability_score(items)

    # Specialised advice
    pregnancy_notes = None
    diabetes_notes  = None
    if profile:
        if profile.is_pregnant:
            pregnancy_notes = await get_pregnancy_advice(
                items, profile.trimester, totals["calories"], totals
            )
        if profile.has_diabetes:
            diabetes_notes = await get_diabetes_advice(
                items, profile.diabetes_type, totals["calories"], totals
            )

    return {
        "food_items":        items,
        "total_calories":    round(totals["calories"], 1),
        "protein_g":         round(totals["protein_g"], 1),
        "carbs_g":           round(totals["carbs_g"], 1),
        "fat_g":             round(totals["fat_g"], 1),
        "fiber_g":           round(totals["fiber_g"], 1),
        "sugar_g":           round(totals["sugar_g"], 1),
        "sodium_mg":         round(totals["sodium_mg"], 1),
        "hidden_macros":     hidden,
        "nutrient_score":    {"score": nutrient_result.score, "grade": nutrient_result.grade, "breakdown": nutrient_result.breakdown},
        "sustainability_score": {
            "score": sustain_result.score,
            "grade": sustain_result.grade,
            "carbon_footprint_kg": sustain_result.carbon_footprint_kg,
            "water_usage_litres": sustain_result.water_usage_litres,
            "land_use_sqm": sustain_result.land_use_sqm,
            "tips": sustain_result.tips
        },
        "advice":            analysis.get("notes", ""),
        "pregnancy_notes":   pregnancy_notes,
        "diabetes_notes":    diabetes_notes,
    }


@router.post("/analyze", summary="Analyze food from image")
async def analyze_image(
    file: UploadFile = File(...),
    meal_type: str = Form(default="meal"),
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if file.content_type not in ALLOWED_MIME:
        raise HTTPException(400, f"Unsupported image type: {file.content_type}")

    image_bytes = await file.read()
    if len(image_bytes) > 10 * 1024 * 1024:  # 10 MB limit
        raise HTTPException(400, "Image too large (max 10 MB)")

    # Step 1: Vision AI analysis
    analysis = await analyze_food_image(image_bytes, file.content_type)

    # Step 2: Hidden macro detection
    hidden  = await detect_hidden_macros(analysis)

    # Step 3: Load user profile for specialised advice
    profile = await db.get(UserProfile, current_user.id)

    result = await _build_response(analysis, hidden, profile, db)

    # Persist log
    log = FoodLog(
        user_id=current_user.id,
        meal_type=meal_type,
        food_items=result["food_items"],
        total_calories=result["total_calories"],
        protein_g=result["protein_g"],
        carbs_g=result["carbs_g"],
        fat_g=result["fat_g"],
        fiber_g=result["fiber_g"],
        sugar_g=result["sugar_g"],
        sodium_mg=result["sodium_mg"],
        hidden_oil_g=hidden.get("estimated_oil_g", 0),
        hidden_sugar_g=hidden.get("estimated_sugar_g", 0),
        hidden_salt_mg=hidden.get("estimated_salt_mg", 0),
        nutrient_score=result["nutrient_score"]["score"],
        sustainability_score=result["sustainability_score"]["score"],
        advice=result["advice"],
        raw_ai_response=analysis
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)

    result["meal_id"] = log.id
    return result


@router.post("/analyze-text", summary="Analyze food from text description")
async def analyze_text(
    request: AnalyzeImageRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if not request.food_description:
        raise HTTPException(400, "food_description is required for text analysis")

    analysis = await analyze_text_description(request.food_description)
    hidden   = await detect_hidden_macros(analysis)
    profile  = await db.get(UserProfile, current_user.id)
    result   = await _build_response(analysis, hidden, profile, db)

    log = FoodLog(
        user_id=current_user.id,
        meal_type=request.meal_type,
        food_items=result["food_items"],
        total_calories=result["total_calories"],
        protein_g=result["protein_g"],
        carbs_g=result["carbs_g"],
        fat_g=result["fat_g"],
        fiber_g=result["fiber_g"],
        sugar_g=result["sugar_g"],
        sodium_mg=result["sodium_mg"],
        hidden_oil_g=hidden.get("estimated_oil_g", 0),
        hidden_sugar_g=hidden.get("estimated_sugar_g", 0),
        hidden_salt_mg=hidden.get("estimated_salt_mg", 0),
        nutrient_score=result["nutrient_score"]["score"],
        sustainability_score=result["sustainability_score"]["score"],
        advice=result["advice"],
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)

    result["meal_id"] = log.id
    return result


@router.get("/history", summary="Get food log history")
async def get_history(
    limit: int = 20,
    offset: int = 0,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    from sqlalchemy import select
    stmt = (
        select(FoodLog)
        .where(FoodLog.user_id == current_user.id)
        .order_by(FoodLog.logged_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return logs