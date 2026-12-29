# FoodSense — Demo Script (Viva / Presentation)

Use this script after running `setup_and_demo.bat`.  
Website: **http://127.0.0.1:8000**

Time needed: **5–8 minutes**

---

## Opening (30 sec)

> “This is **FoodSense**, our major project website. It analyzes a meal for calories and macros, hidden oil sugar and salt, dual nutrient-density and sustainability scores, pregnancy and diabetes guidance, and personalized diet suggestions.”

Show the homepage hero and brand **FoodSense**.

---

## Step 1 — Quick demo button (1 min)

1. Click **Try masala dosa**
2. Scroll through results

Say:

> “With one click we get macros, hidden macro risk, dual scores, pregnancy fit, diabetes fit, and a personalized plan.”

Point to each section briefly.

---

## Step 2 — Image recognition (1–2 min)

1. Upload any food photo  
2. In hint, type e.g. `quinoa bowl` or `burger` or `dosa`  
3. Set Goal = Balanced  
4. Click **Analyze meal**

Say:

> “The recognition pipeline matches the image caption or filename to our food catalog and returns calories and macros with confidence candidates. For the academic demo this runs offline without paid cloud APIs.”

Click an alternate candidate if shown.

---

## Step 3 — Hidden macros (1 min)

Scroll to **Hidden macro detection**.

Compare:

- Garden salad → low oil/sugar/salt  
- Or analyze **Classic Burger & Fries** from chips → high oil and salt

Say:

> “Hidden macros estimate cooking oil, added sugar, and salt that people often miss from a plate photo alone.”

---

## Step 4 — Dual scoring (1 min)

Show **Nutrient density** vs **Sustainability** meters and combined grade.

Say:

> “We use a dual scoring system: how nutritious the meal is per calorie, and how sustainable it is using plant-forward and footprint proxies.”

---

## Step 5 — Pregnancy + diabetes (1–2 min)

1. Set Goal = **Pregnancy** → Analyze **Salmon & Brown Rice** or **Spinach Omelette**  
2. Set Goal = **Diabetes-friendly** → Analyze **Grilled Chicken Salad**, then contrast with **Sweetened Soda**

Say:

> “Pregnancy mode highlights protein, iron, and omega-3 oriented choices. Diabetes mode uses a glycemic-load style score with swaps. These are educational heuristics, not medical prescriptions.”

---

## Step 6 — Personalized plan (1 min)

Show **Personalized diet suggestions**: daily focus, meal ideas, next meal picks, and the manual weekly planner.  
Click a next-meal pick to re-analyze.

Say:

> “Suggestions adapt to the selected goal and diet style: vegetarian, non-vegetarian, or mixed.”

> “For a deeper personalized plan, the user can manually enter calorie, protein, carbohydrate, fat, fiber, sugar, sodium, and water targets, choose cut, bulk, or weight loss, add preferred foods for each meal, and generate Monday only, Monday to Tuesday, any other range, or a full Monday-Sunday diet chart.”

---

## Closing (30 sec)

> “Setup is one click with `setup_and_demo.bat`. Backend is FastAPI; frontend is a responsive website. Future work includes real computer-vision models and clinical rule packs. Thank you.”

Optional: open http://127.0.0.1:8000/docs to show API documentation.

---

## Likely viva questions (short answers)

| Question | Answer |
|----------|--------|
| Is image recognition real ML? | Demo uses keyword/catalog matching; architecture ready for CV model swap. |
| Is this medical advice? | No — academic heuristic guidance only. |
| Why FastAPI? | Fast Python APIs, automatic docs, easy file upload. |
| Why dual score? | Separates health quality from environmental impact. |
| How to run offline? | Local catalog + venv; no paid API keys required. |
