const state = {
  foods: [],
  selectedId: null,
  lastCandidates: [],
  file: null,
  recipe: null,
  amounts: {},
  debounceTimer: null,
  weeklyPlan: null,
  weeklyFormValues: null,
  weeklyAutoKey: "",
  liveOriginal: null,
};

const $ = (id) => document.getElementById(id);
const DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];

async function api(path, options) {
  const res = await fetch(path, options);
  const json = await res.json().catch(() => ({}));
  if (!res.ok || json.ok === false) {
    const detail = json.detail;
    const msg =
      json.error ||
      (typeof detail === "string" ? detail : Array.isArray(detail) ? detail[0]?.msg : null) ||
      `Request failed (${res.status})`;
    throw new Error(msg);
  }
  return json.data;
}

function setStatus(msg) {
  $("status").textContent = msg || "";
}

function fitClass(fit) {
  return `fit ${fit || "good"}`;
}

function esc(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function plannerDefaults(goal) {
  if (goal === "muscle") {
    return { plan_type: "bulk", calories: 2600, protein_g: 150, carbs_g: 320, fat_g: 75, fiber_g: 32, sugar_limit_g: 45, sodium_limit_mg: 2300, water_liters: 3, start_day: "Monday", end_day: "Sunday" };
  }
  if (goal === "weight_loss" || goal === "diabetes") {
    return { plan_type: "weight_loss", calories: 1700, protein_g: 115, carbs_g: 150, fat_g: 50, fiber_g: 35, sugar_limit_g: 25, sodium_limit_mg: 1800, water_liters: 2.7, start_day: "Monday", end_day: "Sunday" };
  }
  return { plan_type: "cut", calories: 1900, protein_g: 130, carbs_g: 180, fat_g: 55, fiber_g: 30, sugar_limit_g: 30, sodium_limit_mg: 2000, water_liters: 2.5, start_day: "Monday", end_day: "Sunday" };
}

function selectedDayCount(startDay, endDay) {
  const start = DAY_NAMES.indexOf(startDay);
  const end = DAY_NAMES.indexOf(endDay);
  if (start < 0 || end < 0) return 7;
  return start <= end ? end - start + 1 : DAY_NAMES.length - start + end + 1;
}

function weeklyPayload() {
  const startDay = $("startDay").value;
  const endDay = $("endDay").value;
  return {
    plan_type: $("planType").value,
    diet_style: $("diet").value,
    days: selectedDayCount(startDay, endDay),
    start_day: startDay,
    end_day: endDay,
    calories: Number($("targetCalories").value || 1800),
    protein_g: Number($("targetProtein").value || 110),
    carbs_g: Number($("targetCarbs").value || 190),
    fat_g: Number($("targetFat").value || 55),
    fiber_g: Number($("targetFiber").value || 30),
    sugar_limit_g: Number($("targetSugar").value || 35),
    sodium_limit_mg: Number($("targetSodium").value || 2000),
    water_liters: Number($("targetWater").value || 2.5),
    focus_foods: $("focusFoods").value || "",
    avoid_foods: $("avoidFoods").value || "",
    breakfast_foods: $("breakfastFoods").value || "",
    lunch_foods: $("lunchFoods").value || "",
    dinner_foods: $("dinnerFoods").value || "",
    snack_foods: $("snackFoods").value || "",
    notes: $("planNotes").value || "",
  };
}

function weeklyPayloadKey() {
  return JSON.stringify(weeklyPayload());
}

function currentAmounts() {
  const out = {};
  Object.entries(state.amounts).forEach(([k, v]) => {
    out[k] = Number(v);
  });
  return out;
}

async function loadFoods() {
  state.foods = await api("/api/foods");
  const chips = $("foodChips");
  chips.innerHTML = "";
  state.foods.forEach((f) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip";
    btn.textContent = f.has_recipe ? `${f.name} ✎` : f.name;
    btn.title = f.has_recipe ? "Editable ingredients" : f.name;
    btn.dataset.id = f.id;
    btn.addEventListener("click", () => {
      state.selectedId = f.id;
      state.file = null;
      state.recipe = null;
      state.amounts = {};
      $("preview").hidden = true;
      $("imageInput").value = "";
      chips.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c.dataset.id === f.id));
      setStatus(`Selected ${f.name} — analyze, then customize ingredients`);
    });
    chips.appendChild(btn);
  });
}

function renderMacros(n) {
  const items = [
    ["Calories", n.calories == null ? "Unavailable" : `${Math.round(n.calories)} kcal`],
    ["Protein", displayNutrient(n.protein_g, "g")],
    ["Carbs", displayNutrient(n.carbs_g, "g")],
    ["Fat", displayNutrient(n.fat_g, "g")],
  ];
  $("macroRow").innerHTML = items
    .map(([label, val]) => `<div class="macro"><span>${label}</span><strong>${val}</strong></div>`)
    .join("");
}

function renderHidden(h) {
  $("hiddenCard").innerHTML = `
    <h3>Hidden macro detection</h3>
    <div class="risk">${esc(h.risk_level)}</div>
    <div class="hidden-stats">
      <div><span>Identified oil</span><strong>${displayNutrient(h.oil_g, "g")}</strong></div>
      <div><span>Added sugar</span><strong>${displayNutrient(h.added_sugar_g, "g")}</strong></div>
      <div><span>Salt equivalent</span><strong>${displayNutrient(h.salt_g, "g")}</strong></div>
    </div>
    <ul class="clean">
      <li>${h.oil_note}</li>
      <li>${h.sugar_note}</li>
      <li>${h.salt_note}</li>
    </ul>
  `;
}

function renderDual(d) {
  const density = d.nutrient_density;
  const sustainability = d.sustainability;
  $("dualCard").innerHTML = `
    <h3>Dual scoring system</h3>
    <div class="dual-grid">
      <div class="score-pill">
        <span>Nutrient density</span>
        <strong>${density == null ? "Unavailable" : density}</strong>
        <span>${esc(d.nutrient_label)}</span>
        <div class="meter"><i style="width:${density || 0}%"></i></div>
      </div>
      <div class="score-pill">
        <span>Sustainability</span>
        <strong>${sustainability == null ? "Unavailable" : sustainability}</strong>
        <span>${esc(d.sustainability_label)}</span>
        <div class="meter"><i style="width:${sustainability || 0}%"></i></div>
      </div>
    </div>
    <p><strong>Combined grade ${d.grade ?? "Unavailable"}</strong> · ${d.combined == null ? "Score unavailable" : `Score ${d.combined}/100`}</p>
    <p>Carbon ${displayNutrient(d.carbon_kg, "kg CO₂e")} · Freshwater ${displayNutrient(d.water_liters, "L")}</p>
    ${d.footprint_note ? `<p class="muted">${esc(d.footprint_note)} Coverage: ${d.footprint_coverage}%.
      <a href="https://ourworldindata.org/grapher/ghg-per-kg-poore" target="_blank" rel="noopener">Carbon data</a> ·
      <a href="https://ourworldindata.org/grapher/water-withdrawals-per-kg-poore" target="_blank" rel="noopener">Water data</a></p>` : ""}
    <ul class="clean">
      ${[...d.highlights, ...d.concerns].map((x) => `<li>${x}</li>`).join("") || "<li>No extra notes.</li>"}
    </ul>
  `;
}

function renderCondition(el, block) {
  el.innerHTML = `
    <h3>${block.title}</h3>
    <div class="${fitClass(block.fit)}">${esc(block.fit)}${block.score == null ? "" : ` · ${block.score}/100`}</div>
    <ul class="clean">
      ${block.bullets.map((b) => `<li>${b}</li>`).join("")}
    </ul>
    ${
      block.swaps?.length
        ? `<p style="margin:0.9rem 0 0.35rem;font-size:0.85rem;color:var(--muted)">Suggested swaps</p>
           <ul class="clean">${block.swaps.map((s) => `<li>${s}</li>`).join("")}</ul>`
        : ""
    }
  `;
}

function renderPlan(p) {
  const defaults = {
    days: 7,
    start_day: "Monday",
    end_day: "Sunday",
    focus_foods: "",
    avoid_foods: "",
    breakfast_foods: "",
    lunch_foods: "",
    dinner_foods: "",
    snack_foods: "",
    notes: "",
    ...plannerDefaults(p.goal),
    ...state.weeklyFormValues,
  };
  $("planCard").innerHTML = `
    <p class="eyebrow">${p.goal.replace("_", " ")} plan</p>
    <h3>${p.headline}</h3>
    <p style="color:var(--muted);margin-top:0">Daily focus</p>
    <ul class="clean">${p.daily_focus.map((x) => `<li>${x}</li>`).join("")}</ul>
    <p style="color:var(--muted);margin:1rem 0 0.35rem">Meal ideas</p>
    <ul class="clean">${p.meal_ideas.map((m) => `<li><strong>${m.meal}:</strong> ${m.idea}</li>`).join("")}</ul>
    <p style="color:var(--muted);margin:1rem 0 0.35rem">Go easy on</p>
    <ul class="clean">${p.avoid.map((x) => `<li>${x}</li>`).join("")}</ul>
    <p style="color:var(--muted);margin:1rem 0 0.35rem">Next meal picks</p>
    <div class="picks">
      ${p.next_meal_picks
        .map(
          (m) => `
        <button type="button" class="pick" data-id="${m.food_id}">
          <strong>${m.name}</strong>
          <span>${esc(m.category)} · ${m.calories} kcal${m.match_score == null ? "" : ` · match ${m.match_score}`}</span>
          <span>${m.why}</span>
        </button>`
        )
        .join("")}
    </div>
    <div class="weekly-builder">
      <div class="weekly-head">
        <div>
          <p class="eyebrow">Manual weekly planner</p>
          <h3>Monday to Sunday diet chart</h3>
          <p class="muted">Enter calories, macros, nutrient limits, foods, and day range for cut, bulk, or weight loss.</p>
        </div>
      </div>
      <form id="weeklyForm" class="weekly-form">
        <label>
          Category
          <select id="planType">
            <option value="cut" ${defaults.plan_type === "cut" ? "selected" : ""}>Cut</option>
            <option value="bulk" ${defaults.plan_type === "bulk" ? "selected" : ""}>Bulk</option>
            <option value="weight_loss" ${defaults.plan_type === "weight_loss" ? "selected" : ""}>Weight loss</option>
          </select>
        </label>
        <label>
          From day
          <select id="startDay">
            ${DAY_NAMES.map((day) => `<option value="${day}" ${defaults.start_day === day ? "selected" : ""}>${day}</option>`).join("")}
          </select>
        </label>
        <label>
          To day
          <select id="endDay">
            ${DAY_NAMES.map((day) => `<option value="${day}" ${defaults.end_day === day ? "selected" : ""}>${day}</option>`).join("")}
          </select>
        </label>
        <div class="day-shortcuts wide-field" aria-label="Quick day selection">
          <button type="button" data-start="Monday" data-end="Sunday">Full week</button>
          ${DAY_NAMES.map((day) => `<button type="button" data-start="${day}" data-end="${day}">${day}</button>`).join("")}
        </div>
        <label>
          Calories/day
          <input type="number" id="targetCalories" min="800" max="5000" step="50" value="${defaults.calories}" />
        </label>
        <label>
          Protein g/day
          <input type="number" id="targetProtein" min="20" max="350" step="5" value="${defaults.protein_g}" />
        </label>
        <label>
          Carbs g/day
          <input type="number" id="targetCarbs" min="20" max="700" step="5" value="${defaults.carbs_g}" />
        </label>
        <label>
          Fat g/day
          <input type="number" id="targetFat" min="10" max="250" step="5" value="${defaults.fat_g}" />
        </label>
        <label>
          Fiber g/day
          <input type="number" id="targetFiber" min="5" max="100" step="1" value="${defaults.fiber_g}" />
        </label>
        <label>
          Sugar limit g/day
          <input type="number" id="targetSugar" min="0" max="200" step="5" value="${defaults.sugar_limit_g}" />
        </label>
        <label>
          Sodium limit mg/day
          <input type="number" id="targetSodium" min="300" max="6000" step="100" value="${defaults.sodium_limit_mg}" />
        </label>
        <label>
          Water L/day
          <input type="number" id="targetWater" min="0.5" max="8" step="0.1" value="${defaults.water_liters}" />
        </label>
        <label class="wide-field">
          Preferred foods / nutrients
          <input type="text" id="focusFoods" value="${esc(defaults.focus_foods)}" placeholder="e.g. dal, paneer, chicken, high protein" />
        </label>
        <label class="wide-field">
          Avoid foods
          <input type="text" id="avoidFoods" value="${esc(defaults.avoid_foods)}" placeholder="e.g. soda, burger, rice" />
        </label>
        <label>
          Breakfast choices
          <input type="text" id="breakfastFoods" value="${esc(defaults.breakfast_foods)}" placeholder="e.g. oats, dosa, eggs" />
        </label>
        <label>
          Lunch choices
          <input type="text" id="lunchFoods" value="${esc(defaults.lunch_foods)}" placeholder="e.g. dal, salad, chicken" />
        </label>
        <label>
          Dinner choices
          <input type="text" id="dinnerFoods" value="${esc(defaults.dinner_foods)}" placeholder="e.g. paneer, salmon, rice" />
        </label>
        <label class="wide-field">
          Snack choices
          <input type="text" id="snackFoods" value="${esc(defaults.snack_foods)}" placeholder="e.g. nuts, chia, yogurt" />
        </label>
        <label class="wide-field">
          Custom plan notes
          <input type="text" id="planNotes" value="${esc(defaults.notes)}" placeholder="e.g. no dinner rice, high iron, low oil" />
        </label>
        <button type="submit" class="btn primary wide">Generate diet chart</button>
      </form>
    <div id="weeklyPlan" class="weekly-plan">
        <p class="muted empty-hint">Enter your targets and generate a diet chart for one day, a range, or the full week.</p>
      </div>
    </div>
  `;
  $("planCard").querySelectorAll(".pick").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.selectedId = btn.dataset.id;
      state.file = null;
      state.amounts = {};
      analyzeCatalog();
      document.getElementById("customize").scrollIntoView({ behavior: "smooth" });
    });
  });
  $("weeklyForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    state.weeklyFormValues = weeklyPayload();
    state.weeklyPlan = null;
    generateWeeklyPlan(false);
  });
  $("weeklyForm")?.querySelectorAll("input, select").forEach((el) => {
    el.addEventListener("change", () => {
      state.weeklyFormValues = weeklyPayload();
    });
  });
  $("weeklyForm")?.querySelectorAll(".day-shortcuts button").forEach((btn) => {
    btn.addEventListener("click", () => {
      $("startDay").value = btn.dataset.start;
      $("endDay").value = btn.dataset.end;
      state.weeklyFormValues = weeklyPayload();
      generateWeeklyPlan(false);
    });
  });

  const key = weeklyPayloadKey();
  if (state.weeklyPlan && state.weeklyAutoKey === key) {
    renderWeeklyPlan(state.weeklyPlan);
  } else if (state.weeklyAutoKey !== key) {
    generateWeeklyPlan(true);
  }
}

function targetLabel(key) {
  return {
    calories: "Calories",
    protein_g: "Protein",
    carbs_g: "Carbs",
    fat_g: "Fat",
    fiber_g: "Fiber",
    sugar_g: "Sugar",
    sodium_mg: "Sodium",
  }[key] || key;
}

function targetUnit(key) {
  if (key === "calories") return "kcal";
  if (key === "sodium_mg") return "mg";
  return "g";
}

function renderTargetFit(fit) {
  if (!fit) return "";
  return `
    <div class="target-fit">
      ${Object.entries(fit)
        .map(([key, value]) => {
          const unit = targetUnit(key);
          return `
        <div class="target-chip ${esc(value.status)}">
          <span>${targetLabel(key)}</span>
          <strong>${value.actual}${unit}</strong>
          <em>${esc(value.status)} vs ${value.target}${unit}</em>
        </div>`;
        })
        .join("")}
    </div>
  `;
}

function renderWeeklyPlan(plan) {
  const target = $("weeklyPlan");
  if (!target) return;
  target.innerHTML = `
    <div class="weekly-summary">
      <div>
        <span>${esc(plan.label)} · ${esc(plan.day_range?.label || "Monday to Sunday")}</span>
        <strong>${plan.targets.calories} kcal</strong>
      </div>
      <div>
        <span>Protein</span>
        <strong>${plan.targets.protein_g}g</strong>
      </div>
      <div>
        <span>Carbs</span>
        <strong>${plan.targets.carbs_g}g</strong>
      </div>
      <div>
        <span>Fat</span>
        <strong>${plan.targets.fat_g}g</strong>
      </div>
      <div>
        <span>Fiber minimum</span>
        <strong>${plan.targets.fiber_g}g</strong>
      </div>
      <div>
        <span>Sugar limit</span>
        <strong>${plan.targets.sugar_limit_g}g</strong>
      </div>
      <div>
        <span>Sodium limit</span>
        <strong>${plan.targets.sodium_limit_mg}mg</strong>
      </div>
      <div>
        <span>Water</span>
        <strong>${plan.targets.water_liters}L</strong>
      </div>
    </div>
    <p class="muted">${esc(plan.guidance)}</p>
    ${plan.user_notes ? `<p class="muted">Notes for manual review: ${esc(plan.user_notes)}</p>` : ""}
    ${plan.database_id ? `<p class="db-note">Saved to MongoDB · ${esc(plan.database_id)}</p>` : ""}
    <div class="strategy-list">
      ${(plan.nutrition_strategy || []).map((item) => `<span>${esc(item)}</span>`).join("")}
    </div>
    <div class="nutrient-rotation">
      ${plan.nutrient_rotation
        .map(
          (n) => `
        <div>
          <strong>${esc(n.nutrient)}</strong>
          <span>${esc(n.target)}</span>
          <em>${esc(n.food_sources)}</em>
        </div>`
        )
        .join("")}
    </div>
    <div class="week-grid">
      ${plan.days
        .map(
          (day) => `
        <article class="day-card">
          <div class="day-top">
            <strong>${esc(day.day)}</strong>
            <span>${esc(day.focus)}</span>
          </div>
          <div class="day-total">
            ${Math.round(day.totals.calories)} kcal · P ${day.totals.protein_g}g · C ${day.totals.carbs_g}g · F ${day.totals.fat_g}g · Fiber ${day.totals.fiber_g}g
          </div>
          ${renderTargetFit(day.target_fit)}
          <p class="hydration-note">${esc(day.hydration || "")}</p>
          <div class="day-meals">
            ${day.meals
              .map(
                (meal) => `
              <div>
                <span>${esc(meal.meal)}</span>
                <strong>${esc(meal.name)}</strong>
                <em>${meal.calories} kcal · P ${meal.protein_g}g · C ${meal.carbs_g}g · F ${meal.fat_g}g · Fiber ${meal.fiber_g}g · Sugar ${meal.sugar_g}g · Sodium ${meal.sodium_mg}mg · ${meal.portion}x</em>
                <small>${esc(meal.why)}</small>
              </div>`
              )
              .join("")}
          </div>
        </article>`
        )
        .join("")}
    </div>
  `;
}

async function generateWeeklyPlan(quiet) {
  const output = $("weeklyPlan");
  if (!output) return;
  if (!quiet) output.innerHTML = `<p class="muted empty-hint">Generating diet chart…</p>`;
  try {
    const data = await api("/api/weekly-plan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(weeklyPayload()),
    });
    state.weeklyFormValues = weeklyPayload();
    state.weeklyPlan = data;
    state.weeklyAutoKey = weeklyPayloadKey();
    renderWeeklyPlan(data);
  } catch (err) {
    output.innerHTML = `<p class="muted empty-hint">${esc(err.message)}</p>`;
  }
}

function renderIngredientBreakdown(lines) {
  if (!lines?.length) return "";
  return `
    <div class="ing-breakdown">
      <p class="eyebrow">Contribution by ingredient</p>
      <div class="ing-bars">
        ${lines
          .filter((l) => l.calories > 0)
          .map((l) => {
            const max = Math.max(...lines.map((x) => x.calories), 1);
            const pct = Math.round((l.calories / max) * 100);
            return `<div class="ing-bar-row">
              <span>${l.name} <em>${l.amount}${l.unit}</em></span>
              <div class="meter"><i style="width:${pct}%"></i></div>
              <strong>${l.calories} kcal</strong>
            </div>`;
          })
          .join("")}
      </div>
    </div>
  `;
}

function renderCustomize(data) {
  const recipe = data.recipe;
  const card = $("customizeCard");
  if (!recipe || !recipe.parts?.length) {
    card.innerHTML = `<p class="muted empty-hint">This item has no editable recipe yet. Pick Masala Dosa, Dal &amp; Rice, or another ✎ meal.</p>`;
    state.recipe = null;
    return;
  }

  state.recipe = recipe;
  if (!Object.keys(state.amounts).length || data.food_id !== state.selectedId) {
    state.amounts = {};
    recipe.parts.forEach((p) => {
      const used = data.amounts_used?.[p.ingredient_id];
      state.amounts[p.ingredient_id] =
        used != null ? used : p.default_amount;
    });
  } else if (data.amounts_used) {
    Object.assign(state.amounts, data.amounts_used);
  }

  card.innerHTML = `
    <div class="customize-head">
      <div>
        <p class="eyebrow">Editable plate</p>
        <h3>${recipe.title}</h3>
        <p class="muted">${recipe.description}</p>
      </div>
      <div class="customize-actions">
        <button type="button" class="btn ghost" id="resetIngredients">Reset defaults</button>
        <button type="button" class="btn primary" id="applyIngredients">Recalculate</button>
      </div>
    </div>
    <div class="ingredient-grid" id="ingredientGrid">
      ${recipe.parts
        .map((p) => {
          const val = state.amounts[p.ingredient_id] ?? p.default_amount;
          const flag =
            (p.flags?.oil && "oil") ||
            (p.flags?.added_sugar && "sugar") ||
            (p.flags?.salt && "salt") ||
            p.role;
          return `
          <label class="ingredient-row" data-id="${p.ingredient_id}">
            <div class="ingredient-top">
              <strong>${p.name}</strong>
              <span class="role-tag">${flag}</span>
            </div>
            <p class="hint">${p.hint || p.unit_label}</p>
            <div class="slider-row">
              <input type="range" min="${p.min_amount}" max="${p.max_amount}" step="${p.step}"
                value="${val}" data-id="${p.ingredient_id}" class="ing-range" />
              <input type="number" min="${p.min_amount}" max="${p.max_amount}" step="${p.step}"
                value="${val}" data-id="${p.ingredient_id}" class="ing-num" />
              <span class="unit">${p.unit}</span>
            </div>
          </label>`;
        })
        .join("")}
    </div>
    ${renderIngredientBreakdown(data.ingredients)}
    <p class="live-note" id="liveNote">Move a slider — macros and scores update to match your plate.</p>
  `;

  const syncPair = (id, value) => {
    state.amounts[id] = Number(value);
    card.querySelectorAll(`[data-id="${id}"]`).forEach((el) => {
      if (el.classList.contains("ing-range") || el.classList.contains("ing-num")) {
        el.value = value;
      }
    });
    scheduleRecalc();
  };

  card.querySelectorAll(".ing-range").forEach((el) => {
    el.addEventListener("input", () => syncPair(el.dataset.id, el.value));
  });
  card.querySelectorAll(".ing-num").forEach((el) => {
    el.addEventListener("change", () => syncPair(el.dataset.id, el.value));
  });
  $("resetIngredients")?.addEventListener("click", () => {
    state.amounts = {};
    recipe.parts.forEach((p) => {
      state.amounts[p.ingredient_id] = p.default_amount;
    });
    analyzeWithIngredients(false);
  });
  $("applyIngredients")?.addEventListener("click", () => analyzeWithIngredients(false));
}

function scheduleRecalc() {
  const note = $("liveNote");
  if (note) note.textContent = "Updating…";
  clearTimeout(state.debounceTimer);
  state.debounceTimer = setTimeout(() => analyzeWithIngredients(true), 350);
}

function renderResult(data) {
  if (data.mode === "live") {
    renderLiveResult(data);
    return;
  }
  ["scores", "guide", "plan"].forEach((id) => { $(id).hidden = false; });
  state.selectedId = data.food_id;
  $("resultShell").hidden = false;
  $("resultName").textContent = data.food_name;
  $("resultEyebrow").textContent = data.customized
    ? "Customized plate"
    : data.vision
      ? "Image recognition"
      : "Catalog analysis";
  $("resultMeta").textContent = `${data.category} · ${data.serving} · ×${data.servings} · Fiber ${data.nutrients.fiber_g}g · Sugar ${data.nutrients.sugar_g}g · Sodium ${data.nutrients.sodium_mg}mg`;
  renderMacros(data.nutrients);

  if (data.vision) {
    $("confidenceBadge").hidden = false;
    $("confidenceVal").textContent = `${Math.round(data.vision.confidence * 100)}%`;
  } else {
    $("confidenceBadge").hidden = true;
  }

  const cand = $("candidates");
  if (data.candidates?.length) {
    cand.hidden = false;
    state.lastCandidates = data.candidates;
    cand.innerHTML = data.candidates
      .map(
        (c) =>
          `<button type="button" data-id="${c.food_id}">${c.food_name} · ${Math.round(c.confidence * 100)}%</button>`
      )
      .join("");
    cand.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.selectedId = btn.dataset.id;
        state.amounts = {};
        if (state.file) analyzeImage(btn.dataset.id);
        else analyzeCatalog();
      });
    });
  } else {
    cand.hidden = true;
  }

  renderCustomize(data);
  renderHidden(data.hidden);
  renderDual(data.dual_score);
  renderCondition($("pregnancyCard"), data.pregnancy);
  renderCondition($("diabetesCard"), data.diabetes);
  renderPlan(data.personalized);

  const note = $("liveNote");
  if (note) note.textContent = "Plate updated from your ingredient amounts.";
}

function displayNutrient(value, unit) {
  return value == null ? "Unavailable" : `${value} ${unit}`;
}

function renderLiveResult(data) {
  state.selectedId = null;
  $("resultShell").hidden = false;
  $("resultEyebrow").textContent = "Whole meal estimate";
  $("resultName").textContent = data.food_name;
  const n = data.nutrients;
  $("resultMeta").textContent = `Fiber ${displayNutrient(n.fiber_g, "g")} · Sugar ${displayNutrient(n.sugar_g, "g")} · Sodium ${displayNutrient(n.sodium_mg, "mg")}`;
  $("confidenceBadge").hidden = true;
  $("candidates").hidden = true;
  renderMacros(n);
  ["scores", "guide", "plan"].forEach((id) => { $(id).hidden = false; });
  renderLiveEditor(data.food_items, data.notes, data.notice);
  renderHidden(data.hidden);
  renderDual(data.dual_score);
  renderCondition($("pregnancyCard"), data.pregnancy);
  renderCondition($("diabetesCard"), data.diabetes);
  renderPlan(data.personalized);
}

function renderLiveEditor(items, notes = "", notice = "") {
  const card = $("customizeCard");
  card.innerHTML = `
    <h3>Meal components</h3>
    <p class="muted">${esc(notice || "Review portions and USDA matches before recalculating.")}</p>
    ${notes ? `<p class="muted">${esc(notes)}</p>` : ""}
    <form id="liveMealForm">
      <div id="liveComponents"></div>
      <div class="live-actions">
        <button type="button" class="btn ghost" id="addComponent">Add food</button>
        ${state.liveOriginal ? '<button type="button" class="btn ghost" id="resetLive">Reset scan portions</button>' : ""}
        <button type="submit" class="btn primary">Recalculate whole meal</button>
      </div>
      <p id="liveStatus" class="muted" role="status"></p>
    </form>`;
  const list = $("liveComponents");

  function appendRow(item = {}) {
    const row = document.createElement("div");
    row.className = "live-component";
    row.dataset.fdcId = item.fdc_id || "";
    row.innerHTML = `
      <label>Food name <input class="live-name" required maxlength="120" value="${esc(item.name || "")}" /></label>
      <label>Portion in grams <input class="live-grams" type="number" required min="0.1" max="5000" step="0.1" value="${esc(item.grams || 100)}" /></label>
      <input class="live-range" type="range" aria-label="Adjust portion" min="0.1" max="${Math.min(5000, Math.max(500, Math.ceil((item.grams || 100) * 2)))}" step="0.1" value="${esc(item.grams || 100)}" />
      <label>USDA search term <input class="live-query" required maxlength="160" value="${esc(item.search_query || "")}" /></label>
      <p class="muted live-match">${item.fdc_id ? `Matched: ${esc(item.description)}` : "Choose a match or use the first search result on recalculation."}</p>
      ${item.nutrients ? `<p class="muted">${displayNutrient(item.nutrients.calories, "kcal")} · P ${displayNutrient(item.nutrients.protein_g, "g")} · C ${displayNutrient(item.nutrients.carbs_g, "g")} · F ${displayNutrient(item.nutrients.fat_g, "g")}</p>` : ""}
      <label class="match-label" hidden>USDA match <select class="live-matches"></select></label>
      <div class="live-actions">
        <button type="button" class="btn ghost find-match">Find USDA matches</button>
        <button type="button" class="btn ghost remove-component">Remove</button>
      </div>`;
    row.querySelector(".live-query").addEventListener("input", () => {
      row.dataset.fdcId = "";
      row.querySelector(".live-match").textContent = "Search term changed. Find a match or recalculate.";
      row.querySelector(".match-label").hidden = true;
    });
    const grams = row.querySelector(".live-grams");
    const range = row.querySelector(".live-range");
    range.addEventListener("input", () => { grams.value = range.value; });
    grams.addEventListener("input", () => {
      if (Number(grams.value) > Number(range.max)) range.max = Math.min(5000, Math.ceil(Number(grams.value)));
      range.value = grams.value;
    });
    row.querySelector(".find-match").addEventListener("click", async (event) => {
      const button = event.currentTarget;
      const query = row.querySelector(".live-query").value.trim();
      if (!query) return;
      button.disabled = true;
      try {
        const matches = await api(`/api/meal/search?q=${encodeURIComponent(query)}`);
        if (row.querySelector(".live-query").value.trim() !== query) return;
        const select = row.querySelector(".live-matches");
        select.replaceChildren();
        matches.forEach((match) => {
          const option = document.createElement("option");
          option.value = match.fdc_id;
          option.textContent = match.description;
          select.appendChild(option);
        });
        if (!matches.length) throw new Error("No complete USDA matches. Try a different search.");
        row.dataset.fdcId = matches[0].fdc_id;
        row.querySelector(".live-match").textContent = `Selected: ${matches[0].description}`;
        row.querySelector(".match-label").hidden = false;
        select.onchange = () => {
          row.dataset.fdcId = select.value;
          row.querySelector(".live-match").textContent = `Selected: ${select.selectedOptions[0].textContent}`;
        };
      } catch (err) {
        $("liveStatus").textContent = err.message;
      } finally {
        button.disabled = false;
      }
    });
    row.querySelector(".remove-component").addEventListener("click", () => {
      if (list.children.length > 1) row.remove();
    });
    list.appendChild(row);
  }
  items.forEach(appendRow);
  card.insertAdjacentHTML("beforeend", renderIngredientBreakdown(items.map((item) => ({
    name: esc(item.name), amount: item.grams, unit: "g", calories: item.nutrients?.calories
  })).filter((item) => item.calories != null)));
  $("addComponent").addEventListener("click", () => {
    if (list.children.length < 16) appendRow();
  });
  $("resetLive")?.addEventListener("click", () => {
    renderLiveEditor(state.liveOriginal.food_items, state.liveOriginal.notes, state.liveOriginal.notice);
    $("liveStatus").textContent = "Original portions restored. Recalculate to update totals and guidance.";
  });
  $("liveMealForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const components = Array.from(list.children).map((row) => ({
      name: row.querySelector(".live-name").value.trim(),
      search_query: row.querySelector(".live-query").value.trim(),
      grams: Number(row.querySelector(".live-grams").value),
      fdc_id: row.dataset.fdcId ? Number(row.dataset.fdcId) : null,
    }));
    const submit = event.currentTarget.querySelector("[type=submit]");
    submit.disabled = true;
    $("liveStatus").textContent = "Recalculating…";
    try {
      const result = await api("/api/meal/estimate", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ components, meal_name: $("resultName").textContent,
          goal: $("goal").value, diet_style: $("diet").value }),
      });
      result.food_name = $("resultName").textContent;
      result.notes = notes;
      renderLiveResult(result);
      $("liveStatus").textContent = "Whole meal updated.";
    } catch (err) {
      $("liveStatus").textContent = err.message;
    } finally {
      submit.disabled = false;
    }
  });
}

async function analyzeWithIngredients(quiet) {
  if (!state.selectedId) return;
  if (!quiet) setStatus("Recalculating from ingredients…");
  try {
    const data = await api("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        food_id: state.selectedId,
        servings: Number($("servings").value || 1),
        goal: $("goal").value,
        diet_style: $("diet").value,
        ingredients: currentAmounts(),
      }),
    });
    renderResult(data);
    if (!quiet) setStatus(data.database_id ? "Custom plate analyzed and saved to MongoDB." : "Custom plate analyzed.");
  } catch (err) {
    setStatus(err.message);
  }
}

async function analyzeCatalog() {
  if (!state.selectedId) {
    setStatus("Pick a catalog food or upload a photo.");
    return;
  }
  setStatus("Analyzing…");
  $("analyzeBtn").disabled = true;
  try {
    const body = {
      food_id: state.selectedId,
      servings: Number($("servings").value || 1),
      goal: $("goal").value,
      diet_style: $("diet").value,
    };
    if (Object.keys(state.amounts).length) {
      body.ingredients = currentAmounts();
    }
    const data = await api("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    renderResult(data);
    setStatus(data.database_id ? "Analysis ready and saved to MongoDB." : "Analysis ready — customize ingredients below if needed.");
    document.getElementById("customize").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    setStatus(err.message);
  } finally {
    $("analyzeBtn").disabled = false;
  }
}

async function analyzeImage(forceFoodId) {
  if (!state.file) return analyzeCatalog();
  setStatus("Recognizing image…");
  $("analyzeBtn").disabled = true;
  try {
    const fd = new FormData();
    fd.append("file", state.file);
    fd.append("goal", $("goal").value);
    fd.append("diet_style", $("diet").value);
    const data = await api("/api/recognize", { method: "POST", body: fd });
    state.amounts = {};
    state.liveOriginal = data;
    renderResult(data);
    setStatus("Photo analyzed. Review the portions and USDA matches below.");
    document.getElementById("customize").scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    setStatus(err.message);
  } finally {
    $("analyzeBtn").disabled = false;
  }
}

function wireUpload() {
  const drop = $("dropzone");
  const input = $("imageInput");
  const preview = $("preview");

  const useFile = (file) => {
    if (!file) return;
    state.file = file;
    state.selectedId = null;
    state.amounts = {};
    document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    const url = URL.createObjectURL(file);
    preview.src = url;
    preview.hidden = false;
    setStatus(`Ready to scan “${file.name}”`);
  };

  drop.addEventListener("click", () => input.click());
  input.addEventListener("change", () => useFile(input.files?.[0]));
  ["dragenter", "dragover"].forEach((evt) =>
    drop.addEventListener(evt, (e) => {
      e.preventDefault();
      drop.classList.add("drag");
    })
  );
  ["dragleave", "drop"].forEach((evt) =>
    drop.addEventListener(evt, (e) => {
      e.preventDefault();
      drop.classList.remove("drag");
    })
  );
  drop.addEventListener("drop", (e) => useFile(e.dataTransfer.files?.[0]));
}

$("scanForm").addEventListener("submit", (e) => {
  e.preventDefault();
  state.amounts = {};
  if (state.file) analyzeImage();
  else analyzeCatalog();
});

$("demoBtn").addEventListener("click", () => {
  state.selectedId = "masala_dosa";
  state.file = null;
  state.amounts = {};
  $("goal").value = "balanced";
  document.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c.dataset.id === "masala_dosa"));
  analyzeCatalog();
});

loadFoods().catch((err) => setStatus(err.message));
wireUpload();
