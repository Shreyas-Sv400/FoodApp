<<<<<<< HEAD
# FoodSense — Major Project

**Intelligent Food Analysis Website**

Academic major project that demonstrates:

1. Food image recognition (calories + macros)  
2. Hidden macro detection (oil, sugar, salt)  
3. Pregnancy nutrition guidance  
4. Diabetes-friendly diet recommendations  
5. Sustainability + nutrient density dual scoring  
6. Personalized diet suggestions, including manual Monday-to-Sunday diet charts for cut, bulk, and weight loss with selectable single days or day ranges  
7. Optional MongoDB storage for analyses, custom ingredients, profiles, and weekly plans  

---

## Quick start (full setup + demo)

1. Install **Python 3.10+** and enable **Add to PATH**  
2. Open `D:\Food App`  
3. Double-click **`setup_and_demo.bat`**  
4. Browser opens **http://127.0.0.1:8000**  

Detailed steps: **[SETUP.md](SETUP.md)**

| Script | Purpose |
|--------|---------|
| `setup_and_demo.bat` | Create venv, install packages, start server, open demo |
| `run.bat` | Start server again after first setup |
| `stop_server.bat` | Stop process on port 8000 |

---

## Documentation (for submission / viva)

| Document | Contents |
|----------|----------|
| [SETUP.md](SETUP.md) | Complete installation and run guide |
| [docs/MAJOR_PROJECT_REPORT.md](docs/MAJOR_PROJECT_REPORT.md) | Abstract, objectives, modules, APIs, limitations |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design diagrams |
| [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) | Step-by-step viva demo speech |

---

## Tech stack

- **Backend:** Python, FastAPI, Uvicorn, Pydantic  
- **Frontend:** HTML, CSS, JavaScript (`static/`)  
- **Database:** MongoDB via PyMongo (optional persistence)  
- **Data:** Offline food catalog + MongoDB records for saved user activity  

---

## Modules

| File | Role |
|------|------|
| `Main.py` | Website server + REST APIs |
| `Database.py` | MongoDB connection, health, and persistence helpers |
| `Food.py` | Catalog + vision keywords |
| `Food Analyzer.py` | Macros, hidden macros, recognition |
| `Scoring.py` | Dual nutrient / sustainability scores |
| `Nutrition Adviser.py` | Pregnancy, diabetes, personalization |
| `Models.py` / `Schemas.py` | Data contracts |
| `static/` | Demo website UI |

---

## Manual run

```bat
cd /d "D:\Food App"
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe Main.py
```

- Website: http://127.0.0.1:8000  
- API docs: http://127.0.0.1:8000/docs  
- Database status: http://127.0.0.1:8000/api/db-status  

### MongoDB setup

FoodSense runs even if MongoDB is unavailable. To enable storage:

1. Install and start MongoDB locally, or use MongoDB Atlas.
2. Copy `.env.example` to `.env`.
3. Set `MONGODB_URI`, `MONGODB_DB`, and `MONGO_SAVE_USER_DATA=true`.
4. Restart the app.

Default database: `foodsense_db`

Collections:

- `meal_analyses`
- `profiles`
- `weekly_diet_plans`

---

## Disclaimer

Demo / academic use only. Not medical advice. Image recognition uses offline catalog matching for reliable demos; replaceable with real CV models in future work.
=======
# FoodApp
>>>>>>> b6e34920ae94b4e9ba2c9b6b1d34ff78069de0a6
