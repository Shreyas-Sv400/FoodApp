# FoodSense — Complete Setup Guide (Major Project)

This guide sets up the **FoodSense** website and demo on a Windows PC for your major project.

---

## 1. Prerequisites

| Requirement | Details |
|-------------|---------|
| OS | Windows 10 / 11 |
| Python | **3.10 or newer** ([python.org](https://www.python.org/downloads/)) |
| MongoDB | Optional: MongoDB Community Server or MongoDB Atlas |
| Browser | Chrome / Edge / Firefox |
| Disk | ~200 MB free (venv + packages) |

During Python install, tick **Add python.exe to PATH**.

Verify in Command Prompt:

```bat
python --version
```

---

## 2. One-click setup + demo (recommended)

1. Open folder: `D:\Food App`
2. Double-click **`setup_and_demo.bat`**
3. Wait until you see **DEMO READY**
4. Browser opens automatically at **http://127.0.0.1:8000**

What the script does:

1. Checks Python  
2. Creates `.venv` virtual environment  
3. Installs `requirements.txt`  
4. Starts `Main.py` (FastAPI server)  
5. Health-checks `/api/health`  
6. Opens the website  

**Keep the “FoodSense Server” window open** while demoing.  
To stop: close that window, or run **`stop_server.bat`**.

Later runs (after first setup): double-click **`run.bat`**, then open http://127.0.0.1:8000

---

## 3. Manual setup (if you prefer)

```bat
cd /d "D:\Food App"
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe Main.py
```

Then open: http://127.0.0.1:8000

API docs (optional): http://127.0.0.1:8000/docs
Database status (optional): http://127.0.0.1:8000/api/db-status

### Optional MongoDB storage

The app works without MongoDB, but MongoDB can store meal history, customized ingredients, profile suggestions, and weekly diet plans.

1. Install MongoDB Community Server, or create a MongoDB Atlas cluster.
2. Copy `.env.example` to `.env`.
3. For local MongoDB, keep:

```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=foodsense_db
MONGO_SAVE_USER_DATA=true
```

4. Restart the app.

Collections created automatically:

- `meal_analyses`
- `profiles`
- `weekly_diet_plans`

---

## 4. Project folder structure

```
D:\Food App\
├── setup_and_demo.bat      ← full setup + launch demo
├── run.bat                 ← start server only
├── stop_server.bat         ← free port 8000
├── requirements.txt
├── .env.example             ← MongoDB environment template
├── README.md
├── SETUP.md                ← this file
├── Main.py                 ← FastAPI entry (website + APIs)
├── Database.py             ← MongoDB connection + persistence
├── Food.py                 ← food catalog + vision keywords
├── Food Analyzer.py        ← macros, hidden macros, image match
├── Scoring.py              ← dual scores
├── Nutrition Adviser.py    ← pregnancy, diabetes, personalization
├── Models.py / Schemas.py
├── docs\
│   ├── MAJOR_PROJECT_REPORT.md
│   ├── DEMO_SCRIPT.md
│   └── ARCHITECTURE.md
└── static\                 ← website UI
    ├── index.html
    ├── styles.css
    └── app.js
```

---

## 5. Demo checklist (for viva / presentation)

1. Open http://127.0.0.1:8000  
2. Click **Try masala dosa** → see macros, ingredient sliders, hidden macros, dual scores, pregnancy & diabetes panels, plan  
3. Change **Goal** to `Pregnancy` or `Diabetes-friendly` → Analyze again  
4. Pick another catalog food (e.g. Burger & Fries) → compare scores  
5. Upload a photo named like `salmon_rice.jpg` or type hint `quinoa bowl` → image recognition path  
6. In **Personalized diet suggestions**, choose `Cut`, `Bulk`, or `Weight loss`, enter calorie/protein/carbs/fat/fiber/sugar/sodium/water targets, add preferred/avoid foods or per-meal choices, and generate one day, any day range, or a full Monday-Sunday diet chart  
7. Show **Hidden macros** (oil / sugar / salt) and **Dual scoring** sections  

Full spoken script: `docs\DEMO_SCRIPT.md`

---

## 6. Troubleshooting

| Problem | Fix |
|---------|-----|
| `python` not found | Reinstall Python with PATH enabled; reopen terminal |
| Port 8000 in use | Run `stop_server.bat`, then `run.bat` |
| Blank page | Confirm server window has no errors; hard-refresh browser (Ctrl+F5) |
| Pip install fails | Check internet; retry `setup_and_demo.bat` |
| Module import errors | Always run from `D:\Food App` via the bat files |

---

## 7. Important disclaimer (state in viva)

FoodSense is an **academic demonstration**. Nutrition, pregnancy, and diabetes outputs are **rule-based heuristics**, not medical advice. Image recognition uses **keyword / catalog matching** for offline demo reliability (can be extended with real ML later).
