# FoodSense — Major Project Report (Documentation)

**Title:** FoodSense — Intelligent Food Analysis Web Application  
**Type:** Major Project (Academic Demo)  
**Stack:** Python, FastAPI, MongoDB, HTML/CSS/JavaScript  
**Path:** `D:\Food App`

---

## 1. Abstract

FoodSense is a web-based food intelligence system that helps users understand what is on their plate. Users can upload a meal image or select a food from a catalog. The system estimates calories and macros, detects hidden oil/sugar/salt, computes a dual score (nutrient density + sustainability), and provides pregnancy nutrition guidance, diabetes-friendly recommendations, and personalized diet suggestions based on user goals.

---

## 2. Problem statement

People often know calorie counts but miss:

- Cooking oils, added sugars, and salt not obvious on a plate
- Whether a meal suits pregnancy or diabetes constraints
- Environmental impact vs nutritional quality
- Personalized next-meal choices

FoodSense addresses these in one demo website suitable for academic evaluation.

---

## 3. Objectives

1. Build a working website with backend APIs and interactive UI
2. Demonstrate food image recognition flow with calories + macros
3. Estimate hidden macros (oil, sugar, salt)
4. Provide pregnancy and diabetes-oriented guidance
5. Implement dual scoring: nutrient density + sustainability
6. Generate personalized diet suggestions from user goals, manual nutrient targets, and selected week days

---

## 4. Features mapped to modules

| Feature | Module | UI section |
|---------|--------|------------|
| Image recognition + macros | `Food Analyzer.py`, `Food.py` | Scan & recognize |
| Hidden oil / sugar / salt | `Food Analyzer.py` | Hidden macros |
| Pregnancy guidance | `Nutrition Adviser.py` | Condition guidance |
| Diabetes-friendly diet | `Nutrition Adviser.py` | Condition guidance |
| Dual scoring | `Scoring.py` | Dual scores |
| Personalized suggestions | `Nutrition Adviser.py` | Personalized plan |
| Website + APIs | `Main.py`, `static/` | Full site |
| MongoDB persistence | `Database.py` | Saved analyses and plans |

---

## 5. System architecture

See `ARCHITECTURE.md` in this folder (or `docs/ARCHITECTURE.md`).

**Flow:**

1. Browser (`static/`) sends requests to FastAPI (`Main.py`)
2. Analyzer builds nutrient + hidden macros
3. Scorer computes dual scores
4. Adviser builds pregnancy, diabetes, and personal plan
5. Optional MongoDB layer stores analyses, customized ingredients, profiles, and weekly plans
6. JSON returned and UI renders all panels

---

## 6. Technology stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| Backend | FastAPI, Uvicorn, Pydantic |
| Frontend | HTML5, CSS3, Vanilla JS |
| Data | Offline food catalog (no paid API required) |
| Database | MongoDB with PyMongo optional persistence |
| Packaging | `requirements.txt`, `.venv`, setup BAT files |

---

## 7. Implementation summary

### 7.1 Food catalog (`Food.py`)
Offline dataset with macros, hidden-macro estimates, sustainability/nutrient baselines, glycemic and pregnancy proxies, and vision keywords.

### 7.2 Analyzer (`Food Analyzer.py`)
- Scales nutrition by servings
- Detects hidden macros with risk levels
- Demo recognition: filename/caption keywords to catalog match (hash fallback)

### 7.3 Dual scoring (`Scoring.py`)
- Nutrient density: protein/fiber density vs sugar/sodium penalties
- Sustainability: plant-forward bias, carbon and water proxies
- Combined grade A–E

### 7.4 Adviser (`Nutrition Adviser.py`)
- Pregnancy fit + swaps
- Diabetes fit from glycemic proxy + macros
- Personalized plans for goals: balanced, pregnancy, diabetes, weight loss, muscle, planet
- Manual weekly planner for cut, bulk, and weight loss with calories, macros, fiber, sugar, sodium, water, food preferences, avoid foods, and per-meal choices

### 7.5 Website
Single-page demo: upload/catalog then live results for all six features.

### 7.6 MongoDB persistence (`Database.py`)
- Connects to MongoDB using `MONGODB_URI` and `MONGODB_DB`
- Keeps the app runnable when MongoDB is unavailable
- Saves data only when `MONGO_SAVE_USER_DATA=true`
- Stores meal analyses, customized ingredient amounts, personalized profiles, and weekly diet plans

---

## 8. API endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Website |
| GET | `/api/health` | Health check |
| GET | `/api/foods` | List/search catalog |
| POST | `/api/analyze` | Analyze by food id |
| POST | `/api/recognize` | Image upload + analysis |
| POST | `/api/personalize` | Plan only |
| POST | `/api/weekly-plan` | Manual diet chart generation |
| GET | `/api/db-status` | MongoDB connection and storage status |
| GET | `/docs` | Swagger UI |

---

## 9. How to run (setup)

Follow `SETUP.md` in the project root. Fastest path: double-click `setup_and_demo.bat`.

---

## 10. Testing / evaluation checklist

- [ ] Health API returns ok: true
- [ ] DB status API reports MongoDB connection and save mode
- [ ] Catalog lists foods
- [ ] Masala dosa demo fills all panels and ingredient sliders
- [ ] Weekly diet chart generates Monday-only, custom day ranges, or Monday-Sunday meals from manual nutrient targets and per-meal preferences
- [ ] Pregnancy goal changes personalized plan
- [ ] Diabetes goal changes advice tone
- [ ] Burger shows high hidden oil/salt and weaker dual scores
- [ ] Image upload with hint `dosa` / `quinoa` returns recognition candidates

---

## 11. Limitations (state honestly in viva)

1. Image recognition is keyword/catalog based, not deep learning CV
2. Nutrition values are estimated catalog data, not lab assays
3. Pregnancy/diabetes guidance is heuristic, not clinical diagnosis
4. MongoDB storage is optional and disabled until configured
5. No user login / authentication yet

---

## 12. Future enhancements

1. Integrate real CV model (TensorFlow/PyTorch or cloud Vision API)
2. Connect USDA / Nutritionix databases
3. User login, profile dashboards, and searchable food history
4. Mobile responsive PWA / Flutter client
5. Clinician-reviewed rule packs for medical modes

---

## 13. Conclusion

FoodSense delivers a complete, runnable major-project website that demonstrates all six required capabilities in one flow: recognize, macros, hidden factors, dual scores, condition guidance, personalized suggestions. It is suitable for setup, live demo, and documentation-based evaluation, with a clear path to production ML and clinical rigor.

---

## 14. References (suggested)

- FastAPI documentation — https://fastapi.tiangolo.com/
- Public dietary guidance materials (motivation only)
- Nutrient profiling and sustainable diet literature (dual-score motivation)
