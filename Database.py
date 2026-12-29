"""MongoDB persistence helpers for FoodSense.

The app works as an offline demo when MongoDB is unavailable. When a MongoDB
server is configured, generated analyses, profile suggestions, and weekly plans
are saved for project history and review.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

try:
    from pymongo import ASCENDING, MongoClient
    from pymongo.errors import PyMongoError, ServerSelectionTimeoutError
except ImportError:  # Allows the app to boot before dependencies are installed.
    ASCENDING = 1
    MongoClient = None
    PyMongoError = Exception
    ServerSelectionTimeoutError = Exception


class MongoStore:
    """Small wrapper around MongoDB with graceful fallback."""

    def __init__(self) -> None:
        self.uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        self.db_name = os.getenv("MONGODB_DB", "foodsense_db")
        self.client: Any = None
        self.db: Any = None
        self.enabled = False
        self.save_user_data = os.getenv("MONGO_SAVE_USER_DATA", "false").lower() == "true"
        self.error: str | None = None

    def connect(self) -> None:
        if MongoClient is None:
            self.error = "pymongo is not installed"
            return

        try:
            self.client = MongoClient(self.uri, serverSelectionTimeoutMS=1200)
            self.client.admin.command("ping")
            self.db = self.client[self.db_name]
            self._ensure_indexes()
            self.enabled = True
            self.error = None
        except ServerSelectionTimeoutError as exc:
            self.enabled = False
            self.error = f"MongoDB unavailable: {exc}"
        except PyMongoError as exc:
            self.enabled = False
            self.error = f"MongoDB error: {exc}"

    def close(self) -> None:
        if self.client is not None:
            self.client.close()

    def health(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "save_user_data": self.save_user_data,
            "database": self.db_name,
            "uri": self._safe_uri(),
            "error": self.error,
        }

    def save_analysis(
        self,
        payload: dict[str, Any],
        source: str,
        request_data: dict[str, Any],
    ) -> str | None:
        return self._insert_one(
            "meal_analyses",
            {
                "source": source,
                "request": request_data,
                "analysis": payload,
            },
        )

    def save_profile(self, payload: dict[str, Any], request_data: dict[str, Any]) -> str | None:
        return self._insert_one(
            "profiles",
            {
                "request": request_data,
                "plan": payload,
            },
        )

    def save_weekly_plan(self, payload: dict[str, Any], request_data: dict[str, Any]) -> str | None:
        return self._insert_one(
            "weekly_diet_plans",
            {
                "request": request_data,
                "plan": payload,
            },
        )

    def _insert_one(self, collection_name: str, document: dict[str, Any]) -> str | None:
        if not self.enabled or self.db is None:
            return None
        if not self.save_user_data:
            return None

        try:
            record = {
                **document,
                "created_at": datetime.now(timezone.utc),
                "app": "FoodSense",
            }
            result = self.db[collection_name].insert_one(record)
            return str(result.inserted_id)
        except PyMongoError as exc:
            self.error = f"MongoDB save failed: {exc}"
            return None

    def _ensure_indexes(self) -> None:
        if self.db is None:
            return

        self.db.meal_analyses.create_index([("created_at", ASCENDING)])
        self.db.meal_analyses.create_index([("analysis.food_id", ASCENDING)])
        self.db.weekly_diet_plans.create_index([("created_at", ASCENDING)])
        self.db.weekly_diet_plans.create_index([("plan.plan_type", ASCENDING)])
        self.db.profiles.create_index([("created_at", ASCENDING)])

    def _safe_uri(self) -> str:
        if "@" not in self.uri:
            return self.uri
        prefix, suffix = self.uri.rsplit("@", 1)
        protocol = prefix.split("://", 1)[0] if "://" in prefix else "mongodb"
        return f"{protocol}://***:***@{suffix}"
