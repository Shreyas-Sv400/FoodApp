# FoodSense

FoodSense estimates the nutrition of an entire photographed meal. Upload a
photo of rice and chicken curry, review the detected components and their
estimated cooked weights, and see the combined calories, protein, carbs and fat.
Fiber, sugar and sodium are shown when available.

## How it works

1. The server validates and resizes the uploaded image, removes metadata, and
   sends it to the Groq vision API for component identification and
   estimated edible weights.
2. Each component is matched against USDA FoodData Central. A search ranking
   favors preparation terms and avoids adding an unrequested starch to a curry
   match. The selected USDA description is shown for review.
3. Each nutrient is scaled by grams / 100 and summed across the entire meal.
   Curry can be treated as a prepared dish including gravy and oil. Avoid
   adding the same oil or rice twice.
4. Edit weights, search for another USDA match, add or remove foods, and
   recalculate. The ingredient contribution chart, guidance and scores update
   with the reviewed meal. Missing nutrient data is displayed as unavailable.

Photos are sent to Groq. Food search terms are sent to USDA. Neither service
is called for the separate offline catalog demo. Estimates may be inaccurate,
especially for hidden ingredients, portion sizes and regional recipes. Review
matches and use measured weights where possible. This is not medical advice.

## Setup

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit .env and set:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_VISION_MODEL=qwen/qwen3.8-27b
FDC_API_KEY=your_usda_api_key
```

Get a Groq API key at https://console.groq.com/keys and a USDA
FoodData Central key at https://fdc.nal.usda.gov/api-key-signup/ . API usage
is subject to Groq's plan limits and pricing. Keep .env private and never commit it. The model
must support image input and Structured Outputs. Older .env files with a
Groq-format key (gsk_...) in OPENAI_API_KEY are also supported. Rename that
variable to GROQ_API_KEY when convenient.

```powershell
.\.venv\Scripts\python.exe Main.py
```

Open http://127.0.0.1:8000 . Choose a JPG, PNG or WebP photo up to 8 MB, then
select **Analyze meal**. Review the components under **Customize ingredients**.
Catalog servings apply to the offline demo. Live scans use the entire pictured
meal and show ingredient contributions, hidden nutrient estimates, dual scores,
general condition guidance and a personalized planning interface.

## Estimates and limitations

The nutrient score is an educational heuristic using protein, fiber and sodium
per 100 kcal. The sustainability score uses estimated carbon intensity for
mapped commodities. Carbon and water use global averages and approximate
cooking yields. Unmapped foods and mixed recipes are excluded from those
figures, and coverage is shown. A combined grade is withheld for partial
coverage. Oil and added sugar are shown only when separately identified.
Salt is a sodium-equivalent estimate. Pregnancy and diabetes panels provide
general information and have no clinical safety score.

The weekly planner selects from an illustrative local catalog, adjusts serving
sizes and reports differences against the supplied targets. It honors catalog
diet tags, food exclusions and per-meal choices. Free-text notes are displayed
as user context only and require manual review. The catalog cannot guarantee
allergen safety or meet every target.

On Windows, setup_and_demo.bat installs dependencies and run.bat starts the app
after setup. Configure .env before scanning.

## API

- POST /api/recognize accepts multipart field file and returns a live meal estimate.
- GET /api/meal/search?q=... returns USDA matches.
- POST /api/meal/estimate accepts a components list with name, search_query,
  grams and optional fdc_id. A selected ID takes precedence over the query.
- POST /api/analyze remains available for the offline catalog.
- GET /docs provides interactive API documentation.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests use mocked external services and need no API keys. Live scans require
working credentials and network access. Legacy files at the repository root
contain earlier prototype code and are not used by the running Main.py app.

## Data attribution

Nutrition data from U.S. Department of Agriculture, Agricultural Research
Service, FoodData Central (https://fdc.nal.usda.gov/).
API documentation: https://fdc.nal.usda.gov/api-guide/

Environmental data from Joseph Poore and Thomas Nemecek (2018), processed by
Our World in Data, CC BY. Sources and methodology are available at
https://ourworldindata.org/grapher/ghg-per-kg-poore and
https://ourworldindata.org/grapher/water-withdrawals-per-kg-poore .
General guidance draws on the CDC's
https://www.cdc.gov/food-safety/foods/pregnant-women.html and
https://www.cdc.gov/diabetes/healthy-eating/diabetes-meal-planning.html .
