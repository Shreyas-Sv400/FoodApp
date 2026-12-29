# FoodSense — System Architecture

## High-level diagram

```text
┌─────────────────────────────────────────────────────────────┐
│                     Browser (Website)                        │
│              static/index.html + app.js + css                │
│  Upload image / catalog pick / goal / diet / servings        │
│  Ingredient sliders + manual weekly nutrient planner         │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP JSON / multipart
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                 Main.py  (FastAPI + Uvicorn)                 │
│  GET /  ·  /api/foods  ·  /api/analyze  ·  /api/recognize    │
└───────┬─────────────┬──────────────┬──────────────┬─────────┘
        │             │              │              │
        ▼             ▼              ▼              ▼
   Food.py     Food Analyzer.py   Scoring.py   Nutrition Adviser.py
  (catalog)    macros + hidden    dual scores  pregnancy / diabetes
               + vision match                  + personalization
        │             │              │              │
        └─────────────┴──────┬───────┴──────────────┘
                             ▼
                      Models.py / Schemas.py
                      (structured results)
                             │
                             ▼
                         Database.py
                    optional MongoDB persistence
```

## Feature pipeline (one analysis)

```text
Food (+ servings, goal, diet)
        │
        ├─► NutrientBreakdown (calories, protein, carbs, fat, …)
        ├─► HiddenMacros (oil, added sugar, salt, risk)
        ├─► DualScore (nutrient density + sustainability)
        ├─► Pregnancy ConditionGuidance
        ├─► Diabetes ConditionGuidance
        ├─► PersonalizedPlan (focus, ideas, next picks)
        ├─► Weekly diet chart (selected days + manual nutrients)
        └─► Optional MongoDB save (analysis, custom ingredients, plan)
```

## Deployment model (major project demo)

- **Local host only:** `127.0.0.1:8000`
- **Database:** MongoDB optional; offline catalog still works without MongoDB
- **Collections:** `meal_analyses`, `profiles`, `weekly_diet_plans`
- **Virtual environment:** `.venv`
- **Launchers:** `setup_and_demo.bat`, `run.bat`, `stop_server.bat`
