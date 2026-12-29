"""
SQLAlchemy ORM models for NutriLens
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship, DeclarativeBase


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True)
    email         = Column(String, unique=True, index=True, nullable=False)
    hashed_pw     = Column(String, nullable=False)
    name          = Column(String)
    created_at    = Column(DateTime, default=datetime.utcnow)

    profile       = relationship("UserProfile", back_populates="user", uselist=False)
    food_logs     = relationship("FoodLog", back_populates="user")


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id"), unique=True)
    age             = Column(Integer)
    weight_kg       = Column(Float)
    height_cm       = Column(Float)
    gender          = Column(String)           # male / female / other
    activity_level  = Column(String)           # sedentary / light / moderate / active
    is_pregnant     = Column(Boolean, default=False)
    trimester       = Column(Integer, nullable=True)  # 1, 2, or 3
    has_diabetes    = Column(Boolean, default=False)
    diabetes_type   = Column(String, nullable=True)   # type1 / type2 / gestational
    diet_preference = Column(String, default="omnivore") # vegan / vegetarian / keto …
    allergies       = Column(JSON, default=list)       # ["gluten", "nuts"]
    daily_cal_goal  = Column(Integer, default=2000)

    user = relationship("User", back_populates="profile")


class FoodLog(Base):
    __tablename__ = "food_logs"

    id              = Column(Integer, primary_key=True, index=True)
    user_id         = Column(Integer, ForeignKey("users.id"))
    logged_at       = Column(DateTime, default=datetime.utcnow)
    meal_type       = Column(String)           # breakfast / lunch / dinner / snack
    image_path      = Column(String, nullable=True)

    # Identified food items (JSON array)
    food_items      = Column(JSON)             # [{"name": "rice", "grams": 150}, ...]
    total_calories  = Column(Float)
    protein_g       = Column(Float)
    carbs_g         = Column(Float)
    fat_g           = Column(Float)
    fiber_g         = Column(Float)
    sugar_g         = Column(Float)
    sodium_mg       = Column(Float)

    # Hidden macro estimates
    hidden_oil_g    = Column(Float, default=0)
    hidden_sugar_g  = Column(Float, default=0)
    hidden_salt_mg  = Column(Float, default=0)

    # Scores (0–100)
    nutrient_score      = Column(Float)
    sustainability_score = Column(Float)

    # AI-generated advice
    advice          = Column(Text, nullable=True)
    raw_ai_response = Column(JSON, nullable=True)

    user = relationship("User", back_populates="food_logs")