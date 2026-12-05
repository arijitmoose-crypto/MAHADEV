/* MY FOOD, MY FITNESS – HEALTH GUIDANCE FOR EVERYONE (MAHADEV HEALTH CARE)
 * Modular Vanilla JavaScript frontend.
 * - Safe DOM node construction (no unsafe HTML injection).
 * - Browser geolocation only triggered on explicit user click.
 * - Sensitive biometrics (height/weight) are never persisted; health contexts are temporary unless opted in.
 */

(() => {
  "use strict";

  const PREFS_STORAGE_KEY = "mahadev_wellness_profile_v2";
  const ACTIVITY_LOG_SESSION_KEY = "mahadev_today_exercise_log_v1";
  const CALORIE_LOG_SESSION_KEY = "mahadev_today_calorie_log_v1";

  const KNOWN_FOOD_IMAGE_IDS = new Set([
    "idli_sambar",
    "ragi_millets_south",
    "rasam_curd_rice",
    "coconut_groundnut_chutney",
    "wheat_chapati_dal",
    "sarson_saag_greens",
    "rajma_chana_north",
    "curd_chaas_dairy",
    "muri_puffed_rice_chana",
    "panta_bhat_fermented_rice",
    "posto_sesame_gourds",
    "east_fish_lentil_jhol",
    "jowar_bajra_bhakri",
    "thepla_khichdi_usal",
    "ne_rice_leafy_beans",
    "ne_soybeans_fermented",
    "boiled_eggs_bhurji",
    "seasonal_local_fruits",
    "sattu_nimbu_hydration",
    "sprouted_moong_salad",
    "custom",
    "substitution",
  ]);

  const FALLBACK_FOOD_SVG_URI =
    "data:image/svg+xml;utf8," +
    encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 250"><rect width="400" height="250" rx="14" fill="#ecf3ef"/><circle cx="200" cy="125" r="65" fill="#ffffff"/><circle cx="200" cy="125" r="48" fill="#d3dfd9"/></svg>'
    );

  const state = {
    options: null,
    education: null,
    locationHierarchy: {},
    preferences: defaultPreferences(),
    data: {
      food_guide: null,
      exercise_guide: null,
      daily_planner: null,
      local_explorer: null,
    },
    activeHealthTopicId: "pregnancy",
    timer: {
      intervalId: null,
      running: false,
      elapsedSeconds: 0,
      targetSeconds: 900,
      activityId: "gentle_walking",
      completedNotified: false,
    },
    activityLog: [],
    calorieLog: [],
    calorieReference: null,
  };

  function defaultPreferences() {
    return {
      display_name: "",
      skipped_profile: false,
      remember_health_contexts: false,
      location: {
        country: "",
        state: "",
        district: "",
        city_village: "",
        detection_method: "skipped",
      },
      age_group: "adult",
      lifestyle_group: "adults",
      occupation: "",
      activity_level: "light",
      mobility_space: "full_mobility",
      dietary_preference: "no_preference",
      cultural_notes: "",
      allergies: [],
      custom_avoidances: [],
      budget_tier: "budget_friendly",
      available_food_ids: [],
      custom_available_foods: [],
      strict_available_only: false,
      cooking_facility: "full_kitchen",
      cooking_time: "15_to_30",
      preferred_activities: [],
      equipment: "no_equipment",
      exercise_time: "20_min",
      health_contexts: [],
      season: "all_season",
    };
  }

  function createFoodVisual(foodId, altText) {
    const safeId = KNOWN_FOOD_IMAGE_IDS.has(foodId) ? foodId : "custom";
    const wrap = el("div", "food-visual-wrap");
    const img = el("img", "food-visual-img");
    img.src = `/static/images/foods/${safeId}.svg`;
    img.alt = altText || "Regional Indian food illustration";
    img.loading = "lazy";
    img.addEventListener("error", () => {
      if (img.src !== FALLBACK_FOOD_SVG_URI) {
        img.src = FALLBACK_FOOD_SVG_URI;
      }
    });
    wrap.appendChild(img);
    return wrap;
  }

  /* ---------- DOM Utilities ---------- */
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function clearNode(node) {
    while (node && node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }

  function setStatus(msg) {
    const node = document.getElementById("live-status");
    if (node) node.textContent = msg;
  }

  function showToast(msg) {
    const box = document.getElementById("toast-container");
    if (!box || !msg) return;
    const item = el("div", "toast-item", msg);
    box.appendChild(item);
    window.setTimeout(() => {
      if (item.parentNode) item.parentNode.removeChild(item);
    }, 3400);
  }

  function formatHMS(totalSeconds) {
    const sec = Math.max(0, Math.floor(totalSeconds));
    const h = String(Math.floor(sec / 3600)).padStart(2, "0");
    const m = String(Math.floor((sec % 3600) / 60)).padStart(2, "0");
    const s = String(sec % 60).padStart(2, "0");
    return `${h}:${m}:${s}`;
  }

  async function fetchJSON(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const payload = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(payload.error || `HTTP ${res.status}`);
    return payload;
  }

  /* ---------- Storage Helpers ---------- */
  function loadLocalPrefs() {
    try {
      const raw = window.localStorage.getItem(PREFS_STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (_err) {
      return null;
    }
  }

  function saveLocalPrefs(prefs) {
    try {
      const safeCopy = {
        ...prefs,
        health_contexts: prefs.remember_health_contexts ? prefs.health_contexts : [],
        cultural_notes: prefs.remember_health_contexts ? prefs.cultural_notes : "",
      };
      window.localStorage.setItem(PREFS_STORAGE_KEY, JSON.stringify(safeCopy));
    } catch (_err) {
      // ignore storage limits
    }
  }

  function loadActivityLog() {
    try {
      const raw = window.sessionStorage.getItem(ACTIVITY_LOG_SESSION_KEY);
      state.activityLog = raw ? JSON.parse(raw) : [];
    } catch (_err) {
      state.activityLog = [];
    }
  }

  function saveActivityLog() {
    try {
      window.sessionStorage.setItem(ACTIVITY_LOG_SESSION_KEY, JSON.stringify(state.activityLog));
    } catch (_err) {
      // ignore
    }
  }

  function loadCalorieLog() {
    try {
      const raw = window.sessionStorage.getItem(CALORIE_LOG_SESSION_KEY);
      state.calorieLog = raw ? JSON.parse(raw) : [];
    } catch (_err) {
      state.calorieLog = [];
    }
  }

  function saveCalorieLog() {
    try {
      window.sessionStorage.setItem(CALORIE_LOG_SESSION_KEY, JSON.stringify(state.calorieLog));
    } catch (_err) {
      // ignore
    }
  }

  /* ---------- Initialization ---------- */
  async function init() {
    loadActivityLog();
    loadCalorieLog();
    bindEvents();

    try {
      const [optionsData, educationData, serverPrefs] = await Promise.all([
        fetchJSON("/api/options"),
        fetchJSON("/api/education"),
        fetchJSON("/api/preferences"),
      ]);

      state.options = optionsData;
      state.education = educationData;
      state.locationHierarchy = optionsData.locations?.hierarchy || {};

      state.preferences = loadLocalPrefs() || serverPrefs.preferences || defaultPreferences();

      populateDropdownsAndChecklists();
      syncFormFromPrefs();
      renderEducationTab();
      renderActivityLog();
      renderCalorieMeterUI();
      updateTimerMetricsUI();
      initPlatformEnhancements();

      await refreshAllRecommendations();
      await runDurationCalculator();
      await runBMICalculator();
      await runCalorieCalculator();
    } catch (err) {
      setStatus(`Initialization error: ${err.message}`);
    }
  }

  /* ---------- Populate Form Controls ---------- */
  function populateDropdownsAndChecklists() {
    const lifestyleSel = document.getElementById("pref-lifestyle");
    clearNode(lifestyleSel);
    (state.options.lifestyle_groups || []).forEach((g) => {
      const opt = el("option", "", g.label);
      opt.value = g.id;
      opt.title = g.focus;
      lifestyleSel.appendChild(opt);
    });

    const dietSel = document.getElementById("pref-diet");
    clearNode(dietSel);
    (state.options.dietary_traditions || []).forEach((d) => {
      const opt = el("option", "", d.label);
      opt.value = d.id;
      opt.title = d.description;
      dietSel.appendChild(opt);
    });

    const allergensBox = document.getElementById("allergens-group");
    clearNode(allergensBox);
    (state.options.allergens || []).forEach((a) => {
      const lbl = el("label", "check-option");
      const inp = el("input");
      inp.type = "checkbox";
      inp.name = "allergies";
      inp.value = a.id;
      lbl.append(inp, el("span", "", a.label));
      allergensBox.appendChild(lbl);
    });

    const prefActsBox = document.getElementById("preferred-activities-group");
    const durActSel = document.getElementById("dur-activity");
    const timerActSel = document.getElementById("timer-activity-select");
    clearNode(prefActsBox);
    clearNode(durActSel);
    clearNode(timerActSel);

    (state.options.exercise_timer_activities || []).forEach((act) => {
      // Preferred activity checkbox
      const lbl = el("label", "check-option");
      const inp = el("input");
      inp.type = "checkbox";
      inp.name = "preferred_activities";
      inp.value = act.id;
      lbl.append(inp, el("span", "", act.label));
      prefActsBox.appendChild(lbl);

      // Calculator & Timer dropdowns
      const o1 = el("option", "", act.label);
      o1.value = act.id;
      durActSel.appendChild(o1);

      const o2 = el("option", "", `${act.label} (~${act.steps_per_min} steps/min)`);
      o2.value = act.id;
      timerActSel.appendChild(o2);
    });

    // Location countries
    const countrySel = document.getElementById("loc-country");
    clearNode(countrySel);
    countrySel.appendChild(el("option", "", "Skip / Any")).value = "";
    Object.keys(state.locationHierarchy).forEach((c) => {
      const opt = el("option", "", c);
      opt.value = c;
      countrySel.appendChild(opt);
    });

    refreshAvailableFoodsChecklist();

    const calFoodSel = document.getElementById("cal-food-select");
    if (calFoodSel) {
      clearNode(calFoodSel);
      (state.options.catalog_foods || []).forEach((f) => {
        const opt = el(
          "option",
          "",
          `${f.name} (~${f.approx_calories || 200} kcal · ${f.serving_label || "1 serving"})`
        );
        opt.value = f.id;
        calFoodSel.appendChild(opt);
      });
    }
  }

  function populateStates(country, selectedState = "") {
    const sel = document.getElementById("loc-state");
    clearNode(sel);
    sel.appendChild(el("option", "", "Skip / Any")).value = "";
    const states = state.locationHierarchy[country] || {};
    Object.keys(states).forEach((st) => {
      const o = el("option", "", st);
      o.value = st;
      sel.appendChild(o);
    });
    if (selectedState && states[selectedState]) sel.value = selectedState;
  }

  function populateDistricts(country, stateName, selectedDistrict = "") {
    const sel = document.getElementById("loc-district");
    clearNode(sel);
    sel.appendChild(el("option", "", "Skip / Any")).value = "";
    const dists = (state.locationHierarchy[country] || {})[stateName] || {};
    Object.keys(dists).forEach((d) => {
      const o = el("option", "", d);
      o.value = d;
      sel.appendChild(o);
    });
    if (selectedDistrict && dists[selectedDistrict]) sel.value = selectedDistrict;
  }

  function populateCities(country, stateName, district, selectedCity = "") {
    const sel = document.getElementById("loc-city");
    clearNode(sel);
    sel.appendChild(el("option", "", "Skip / Any")).value = "";
    const cities = ((state.locationHierarchy[country] || {})[stateName] || {})[district] || [];
    cities.forEach((c) => {
      const o = el("option", "", c);
      o.value = c;
      sel.appendChild(o);
    });
    if (selectedCity && cities.includes(selectedCity)) sel.value = selectedCity;
  }

  function refreshAvailableFoodsChecklist() {
    const container = document.getElementById("available-foods-checklist");
    clearNode(container);
    const diet = document.getElementById("pref-diet").value || "no_preference";
    const selectedAllergies = new Set(
      Array.from(document.querySelectorAll('input[name="allergies"]:checked')).map((i) => i.value)
    );
    const chosenSet = new Set(state.preferences.available_food_ids || []);

    (state.options?.catalog_foods || []).forEach((food) => {
      if (diet !== "no_preference" && !(food.diet_tags || []).includes(diet)) return;
      if ((food.allergens || []).some((a) => selectedAllergies.has(a))) return;

      const lbl = el("label", "check-option");
      const inp = el("input");
      inp.type = "checkbox";
      inp.name = "available_food_ids";
      inp.value = food.id;
      inp.checked = chosenSet.has(food.id);
      lbl.append(inp, el("span", "", food.name));
      container.appendChild(lbl);
    });
  }

  function renderCustomFoodTags() {
    const box = document.getElementById("custom-food-tags");
    clearNode(box);
    (state.preferences.custom_available_foods || []).forEach((name, idx) => {
      const pill = el("span", "tag-pill");
      pill.appendChild(el("span", "", name));
      const rm = el("button", "", "×");
      rm.type = "button";
      rm.setAttribute("aria-label", `Remove ${name}`);
      rm.addEventListener("click", () => {
        state.preferences.custom_available_foods.splice(idx, 1);
        renderCustomFoodTags();
      });
      pill.appendChild(rm);
      box.appendChild(pill);
    });
  }

  /* ---------- Sync Form <-> State ---------- */
  function syncFormFromPrefs() {
    const p = state.preferences;
    const loc = p.location || {};

    const cSel = document.getElementById("loc-country");
    cSel.value = loc.country && state.locationHierarchy[loc.country] ? loc.country : "";
    populateStates(cSel.value, loc.state || "");
    populateDistricts(cSel.value, document.getElementById("loc-state").value, loc.district || "");
    populateCities(
      cSel.value,
      document.getElementById("loc-state").value,
      document.getElementById("loc-district").value,
      loc.city_village || ""
    );

    const citySel = document.getElementById("loc-city");
    document.getElementById("loc-custom-city").value =
      loc.city_village && citySel.value !== loc.city_village ? loc.city_village : "";

    document.getElementById("pref-season").value = p.season || "all_season";
    document.getElementById("pref-lifestyle").value = p.lifestyle_group || "adults";
    document.getElementById("pref-age-group").value = p.age_group || "adult";
    document.getElementById("pref-occupation").value = p.occupation || "";
    document.getElementById("pref-budget").value = p.budget_tier || "budget_friendly";
    document.getElementById("pref-facility").value = p.cooking_facility || "full_kitchen";
    document.getElementById("pref-cook-time").value = p.cooking_time || "15_to_30";
    document.getElementById("pref-diet").value = p.dietary_preference || "no_preference";
    document.getElementById("pref-cultural-notes").value = p.cultural_notes || "";
    document.getElementById("pref-avoidances").value = (p.custom_avoidances || []).join(", ");
    document.getElementById("pref-strict-available").checked = Boolean(p.strict_available_only);
    document.getElementById("pref-activity-level").value = p.activity_level || "light";
    document.getElementById("pref-mobility").value = p.mobility_space || "full_mobility";
    document.getElementById("pref-equipment").value = p.equipment || "no_equipment";
    document.getElementById("pref-ex-time").value = p.exercise_time || "20_min";
    document.getElementById("pref-remember-health").checked = Boolean(p.remember_health_contexts);

    document.querySelectorAll('input[name="allergies"]').forEach((box) => {
      box.checked = (p.allergies || []).includes(box.value);
    });
    document.querySelectorAll('input[name="preferred_activities"]').forEach((box) => {
      box.checked = (p.preferred_activities || []).includes(box.value);
    });
    document.querySelectorAll('input[name="health_contexts"]').forEach((box) => {
      box.checked = (p.health_contexts || []).includes(box.value);
    });

    refreshAvailableFoodsChecklist();
    renderCustomFoodTags();
  }

  function collectPrefsFromForm() {
    const country = document.getElementById("loc-country").value;
    const stateVal = document.getElementById("loc-state").value;
    const district = document.getElementById("loc-district").value;
    const customCity = document.getElementById("loc-custom-city").value.trim();
    const cityDropdown = document.getElementById("loc-city").value;
    const cityVillage = customCity || cityDropdown;

    const allergies = Array.from(document.querySelectorAll('input[name="allergies"]:checked')).map((i) => i.value);
    const prefActivities = Array.from(document.querySelectorAll('input[name="preferred_activities"]:checked')).map((i) => i.value);
    const healthContexts = Array.from(document.querySelectorAll('input[name="health_contexts"]:checked')).map((i) => i.value);
    const availableFoodIds = Array.from(document.querySelectorAll('input[name="available_food_ids"]:checked')).map((i) => i.value);
    const customAvoidances = document
      .getElementById("pref-avoidances")
      .value.split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const hasLoc = Boolean(country || stateVal || district || cityVillage);

    return {
      display_name: "",
      skipped_profile: false,
      remember_health_contexts: document.getElementById("pref-remember-health").checked,
      location: {
        country,
        state: stateVal,
        district,
        city_village: cityVillage,
        detection_method: hasLoc
          ? state.preferences.location?.detection_method === "browser_geolocation"
            ? "browser_geolocation"
            : "manual"
          : "skipped",
      },
      age_group: document.getElementById("pref-age-group").value,
      lifestyle_group: document.getElementById("pref-lifestyle").value,
      occupation: document.getElementById("pref-occupation").value.trim(),
      activity_level: document.getElementById("pref-activity-level").value,
      mobility_space: document.getElementById("pref-mobility").value,
      dietary_preference: document.getElementById("pref-diet").value,
      cultural_notes: document.getElementById("pref-cultural-notes").value.trim(),
      allergies,
      custom_avoidances: customAvoidances,
      budget_tier: document.getElementById("pref-budget").value,
      available_food_ids: availableFoodIds,
      custom_available_foods: [...(state.preferences.custom_available_foods || [])],
      strict_available_only: document.getElementById("pref-strict-available").checked,
      cooking_facility: document.getElementById("pref-facility").value,
      cooking_time: document.getElementById("pref-cook-time").value,
      preferred_activities: prefActivities,
      equipment: document.getElementById("pref-equipment").value,
      exercise_time: document.getElementById("pref-ex-time").value,
      health_contexts: healthContexts,
      season: document.getElementById("pref-season").value,
    };
  }

  /* ---------- Backend Sync & Renderers ---------- */
  async function refreshAllRecommendations(collectFromUI = false) {
    if (collectFromUI) {
      state.preferences = collectPrefsFromForm();
    }
    saveLocalPrefs(state.preferences);

    const res = await fetchJSON("/api/recommendations", {
      method: "POST",
      body: JSON.stringify(state.preferences),
    });

    state.preferences = res.preferences;
    state.data.food_guide = res.food_guide;
    state.data.exercise_guide = res.exercise_guide;
    state.data.daily_planner = res.daily_planner;
    state.data.local_explorer = res.local_explorer;

    updateProfileSummaryPill();
    renderFoodGuideTab();
    renderExerciseGuideTab();
    renderDailyPlannerTab();
    renderLocalExplorerTab();
    await runCalorieCalculator();
  }

  function updateProfileSummaryPill() {
    const pill = document.getElementById("profile-summary-pill");
    const p = state.preferences;
    if (p.skipped_profile) {
      pill.textContent = "Profile: General View (Skipped)";
      return;
    }
    const region = p.location?.state || p.location?.country || "All Regions";
    const dietLabel = (p.dietary_preference || "diverse").replace("_", "-");
    const lifeLabel = (p.lifestyle_group || "adults").replaceAll("_", " ");
    pill.textContent = `${region} · ${lifeLabel} · ${dietLabel}`;
  }

  /* ---------- Tab 1: Food Guide ---------- */
  function renderFoodGuideTab() {
    const fg = state.data.food_guide;
    if (!fg) return;

    const banner = document.getElementById("food-provenance-banner");
    clearNode(banner);
    banner.appendChild(el("strong", "", `Region: ${fg.provenance.region_display} (${fg.provenance.macro_region}) · `));
    banner.appendChild(document.createTextNode(fg.provenance.label));

    const warnBox = document.getElementById("food-clinical-warnings");
    clearNode(warnBox);
    (fg.clinical_warnings || []).forEach((w) => {
      const box = el("article", "clinical-notice");
      box.appendChild(el("h3", "", w.label));
      box.appendChild(el("p", "", w.warning));
      warnBox.appendChild(box);
    });

    const plateBox = document.getElementById("balanced-plate-box");
    clearNode(plateBox);
    const bp = fg.balanced_plate_explanation || {};
    plateBox.appendChild(el("h2", "", bp.heading || "Balanced Regional Plate"));
    plateBox.appendChild(el("p", "", bp.summary || ""));
    plateBox.appendChild(el("div", "why-box", `Why this plate: ${bp.why_this_plate || ""}`));

    const mealsGrid = document.getElementById("food-meals-grid");
    clearNode(mealsGrid);
    ["breakfast", "lunch", "snack", "dinner"].forEach((slotKey) => {
      const meal = fg.meals[slotKey];
      if (!meal) return;
      const card = el("article", "item-card");
      const primaryItem = (meal.items && meal.items[0]) || {};
      card.appendChild(createFoodVisual(primaryItem.id || "custom", `${meal.title} visual`));
      card.appendChild(el("span", "slot-kicker", slotKey.toUpperCase()));
      card.appendChild(el("h3", "", meal.title));

      let mealApproxKcal = 0;
      (meal.items || []).forEach((item) => {
        mealApproxKcal += Number(item.approx_calories || 200);
        const badgeRow = el("div", "badge-row");
        badgeRow.appendChild(
          el(
            "span",
            item.is_user_selected_available ? "badge badge-obtainable" : "badge badge-regional",
            item.data_status_label
          )
        );
        badgeRow.appendChild(el("span", "badge badge-neutral", `~${item.approx_calories || 200} kcal`));
        card.appendChild(badgeRow);
        if (item.nutritional_role) {
          card.appendChild(el("p", "muted-text", `${item.name}: ${item.nutritional_role}`));
        }
        if (item.preparation_ideas) {
          card.appendChild(el("p", "", `Prep idea: ${item.preparation_ideas}`));
        }
      });

      card.appendChild(el("div", "why-box", `Why this fits you: ${meal.why_recommended}`));

      if (meal.alternatives && meal.alternatives.length > 0) {
        const altNames = meal.alternatives.map((a) => a.name).join(" · ");
        card.appendChild(el("p", "muted-text", `Local alternatives: ${altNames}`));
      }

      const actionRow = el("div", "card-action-row");
      const logBtn = el("button", "btn btn-secondary btn-sm", "+ Log to Calorie Meter");
      logBtn.type = "button";
      logBtn.addEventListener("click", () => {
        logFoodToCalorieMeter({
          name: meal.title,
          calories: mealApproxKcal || 250,
          mealSlot: slotKey,
          portion: 1,
          servingLabel: primaryItem.serving_label || "1 meal serving",
        });
      });
      actionRow.appendChild(logBtn);
      card.appendChild(actionRow);

      mealsGrid.appendChild(card);
    });
  }

  /* ---------- Tab 2: Exercise Guide ---------- */
  function renderExerciseGuideTab() {
    const eg = state.data.exercise_guide;
    if (!eg) return;

    const banner = document.getElementById("exercise-safety-banner");
    clearNode(banner);
    banner.appendChild(el("strong", "", "Safety First: "));
    banner.appendChild(document.createTextNode(eg.safety_check_banner));

    const noticesBox = document.getElementById("exercise-clinical-notices");
    clearNode(noticesBox);
    (eg.clinical_notices || []).forEach((n) => {
      const box = el("article", "clinical-notice");
      box.appendChild(el("h3", "", n.label));
      box.appendChild(el("p", "", n.message));
      noticesBox.appendChild(box);
    });

    const grid = document.getElementById("exercise-cards-grid");
    clearNode(grid);
    (eg.recommended_routines || []).forEach((r) => {
      const card = el("article", "item-card");
      card.appendChild(el("h3", "", r.title));

      const badges = el("div", "badge-row");
      badges.appendChild(el("span", "badge badge-obtainable", `${r.duration_minutes} mins target`));
      badges.appendChild(el("span", "badge badge-neutral", `~${r.estimated_steps} steps equiv.`));
      badges.appendChild(el("span", "badge badge-regional", r.intensity));
      if (r.requires_clinical_clearance) {
        badges.appendChild(el("span", "badge badge-caution", "Seek clinical/adapted clearance"));
      }
      card.appendChild(badges);

      card.appendChild(el("p", "", r.how_to));
      card.appendChild(el("div", "why-box", `Why this suits you: ${r.why_recommended}`));
      card.appendChild(el("div", "item-clinical-note", `Safety check: ${r.safety_note}`));

      const launchBtn = el("button", "btn btn-primary btn-sm", "Launch in Exercise Timer");
      launchBtn.type = "button";
      launchBtn.addEventListener("click", () => {
        launchInLiveTimer(r.timer_activity_id, r.duration_minutes);
      });
      card.appendChild(launchBtn);

      grid.appendChild(card);
    });
  }

  /* ---------- Tab 3: Calculators & Live Exercise Timer ---------- */
  async function runBMICalculator() {
    const unit = document.getElementById("bmi-unit").value;
    const payload = {
      unit_system: unit,
      age_group: state.preferences.age_group,
      health_contexts: state.preferences.health_contexts,
    };
    if (unit === "imperial") {
      payload.weight_lbs = document.getElementById("bmi-weight-lbs").value;
      payload.height_ft = document.getElementById("bmi-height-ft").value;
      payload.height_in = document.getElementById("bmi-height-in").value;
    } else {
      payload.weight_kg = document.getElementById("bmi-weight-kg").value;
      payload.height_cm = document.getElementById("bmi-height-cm").value;
    }

    const res = await fetchJSON("/api/calculators/bmi", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    const box = document.getElementById("bmi-result-box");
    clearNode(box);

    if (res.provided && res.bmi_value !== null) {
      box.appendChild(el("strong", "", `BMI Reading: ${res.bmi_value} kg/m² — ${res.category_label}`));
    } else {
      box.appendChild(el("strong", "", res.category_label));
    }

    // Visual reference scale
    const bar = el("div", "bmi-scale-bar");
    (res.scale_bands || []).forEach((b) => {
      const band = el("div", b.id === res.category_id ? "bmi-band active" : "bmi-band", b.label);
      bar.appendChild(band);
    });
    box.appendChild(bar);

    box.appendChild(el("div", "why-box", `Why & Meaning: ${res.why_explained}`));
    box.appendChild(el("p", "muted-text", `Limitations: ${res.limitations_note}`));
    box.appendChild(el("p", "", `Next Steps: ${res.next_steps_education}`));
    if (res.clinical_referral) {
      box.appendChild(el("div", "item-clinical-note", `Professional Care Guidance: ${res.clinical_referral}`));
    }
  }

  async function runDurationCalculator() {
    const payload = {
      activity_id: document.getElementById("dur-activity").value,
      intensity: document.getElementById("dur-intensity").value,
      fitness_level: document.getElementById("dur-fitness").value,
      age_group: state.preferences.age_group,
    };

    const res = await fetchJSON("/api/calculators/exercise-duration", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    const box = document.getElementById("duration-result-box");
    clearNode(box);

    const badges = el("div", "badge-row");
    badges.appendChild(el("span", "badge badge-obtainable", `Target: ${res.target_minutes} mins`));
    badges.appendChild(el("span", "badge badge-neutral", `Est. ${res.estimated_steps} steps`));
    badges.appendChild(el("span", "badge badge-regional", `${res.steps_per_minute} steps/min cadence`));
    box.appendChild(badges);

    const b = res.breakdown || {};
    box.appendChild(
      el(
        "p",
        "",
        `Session Structure: ${b.warmup_minutes} min Warm-Up → ${b.main_minutes} min Main Activity → ${b.cooldown_minutes} min Cool-Down`
      )
    );
    box.appendChild(el("div", "why-box", `Why this duration fits: ${res.why_explained}`));
    box.appendChild(el("div", "item-clinical-note", res.safety_and_rest_advice));

    const launchBtn = el("button", "btn btn-secondary btn-sm", "Start This in Live Exercise Timer");
    launchBtn.type = "button";
    launchBtn.addEventListener("click", () => {
      launchInLiveTimer(res.activity_id, res.target_minutes);
    });
    box.appendChild(launchBtn);
  }

  /* ---------- Educational Calorie Meter & Food Intake Tracker ---------- */
  async function runCalorieCalculator() {
    const unit = document.getElementById("bmi-unit")?.value || "metric";
    const genderSel = document.getElementById("cal-gender");
    const occSel = document.getElementById("cal-occupation");
    const condSel = document.getElementById("cal-health-condition");

    const checkedHealth = Array.from(
      document.querySelectorAll('input[name="health_contexts"]:checked')
    ).map((c) => c.value);
    const activeAgeGroup = document.getElementById("pref-age-group")?.value || state.preferences.age_group || "adult";

    const payload = {
      age_group: activeAgeGroup,
      gender: genderSel ? genderSel.value : "unspecified",
      occupation_activity: occSel ? occSel.value : state.preferences.activity_level || "light",
      health_condition: condSel ? condSel.value : "general_healthy_eating",
      health_contexts: checkedHealth.length > 0 ? checkedHealth : state.preferences.health_contexts || [],
      unit_system: unit,
    };

    if (unit === "imperial") {
      payload.weight_lbs = document.getElementById("bmi-weight-lbs")?.value || "";
      payload.height_ft = document.getElementById("bmi-height-ft")?.value || "";
      payload.height_in = document.getElementById("bmi-height-in")?.value || "";
    } else {
      payload.weight_kg = document.getElementById("bmi-weight-kg")?.value || "";
      payload.height_cm = document.getElementById("bmi-height-cm")?.value || "";
    }

    const res = await fetchJSON("/api/calculate-calories", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    state.calorieReference = res;
    const outBox = document.getElementById("calorie-ref-result");
    if (outBox) {
      clearNode(outBox);
      outBox.appendChild(
        el(
          "strong",
          "",
          `Educational Daily Energy Estimate: ${res.min_kcal.toLocaleString()} – ${res.max_kcal.toLocaleString()} kcal / day`
        )
      );
      const badges = el("div", "badge-row");
      badges.appendChild(el("span", "badge badge-regional", res.method_label));
      badges.appendChild(el("span", "badge badge-neutral", res.occupation_label));
      outBox.appendChild(badges);

      outBox.appendChild(el("div", "why-box", res.educational_disclaimer));
      if (res.maternal_note) {
        outBox.appendChild(el("div", "item-clinical-note", res.maternal_note));
      }
      if (res.clinical_reminder) {
        outBox.appendChild(el("div", "item-clinical-note", res.clinical_reminder));
      }
    }

    renderCalorieMeterUI();
  }

  function logFoodToCalorieMeter({ name, calories, mealSlot, portion, servingLabel }) {
    const safePortion = Math.max(0.25, Number(portion) || 1);
    const baseKcal = Math.max(5, Number(calories) || 0);
    const totalKcal = Math.round(baseKcal * safePortion);

    state.calorieLog.unshift({
      id: `${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
      name: String(name || "Regional Food"),
      calories: totalKcal,
      mealSlot: ["breakfast", "lunch", "dinner", "snack"].includes(mealSlot) ? mealSlot : "lunch",
      portion: safePortion,
      servingLabel: servingLabel || "1 serving",
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    });
    saveCalorieLog();
    renderCalorieMeterUI();
    setStatus(`Logged ${name} (${safePortion}x, ~${totalKcal} kcal) to Calorie Meter.`);
  }

  function renderCalorieMeterUI() {
    const totalEl = document.getElementById("cal-consumed-total");
    const badgeEl = document.getElementById("cal-ref-range-badge");
    const fillEl = document.getElementById("cal-gauge-fill");
    const trackEl = document.getElementById("cal-gauge-track");
    const statusEl = document.getElementById("cal-gauge-status");
    const listEl = document.getElementById("calorie-food-log-list");
    if (!totalEl || !fillEl || !listEl) return;

    const mealTotals = { breakfast: 0, lunch: 0, dinner: 0, snack: 0 };
    let totalConsumed = 0;
    state.calorieLog.forEach((entry) => {
      const kcal = Number(entry.calories) || 0;
      totalConsumed += kcal;
      if (Object.prototype.hasOwnProperty.call(mealTotals, entry.mealSlot)) {
        mealTotals[entry.mealSlot] += kcal;
      }
    });

    totalEl.textContent = `${totalConsumed.toLocaleString()} kcal`;
    document.getElementById("cal-meal-breakfast").textContent = `${mealTotals.breakfast} kcal`;
    document.getElementById("cal-meal-lunch").textContent = `${mealTotals.lunch} kcal`;
    document.getElementById("cal-meal-dinner").textContent = `${mealTotals.dinner} kcal`;
    document.getElementById("cal-meal-snack").textContent = `${mealTotals.snack} kcal`;

    const ref = state.calorieReference || { min_kcal: 1900, max_kcal: 2300, midpoint_kcal: 2100 };
    badgeEl.textContent = `${ref.min_kcal.toLocaleString()} – ${ref.max_kcal.toLocaleString()} kcal`;

    const pct = Math.min(100, Math.round((totalConsumed / Math.max(1, ref.max_kcal)) * 100));
    fillEl.style.width = `${pct}%`;
    trackEl.setAttribute("aria-valuenow", String(pct));
    fillEl.classList.remove("in-range", "above-range");

    if (totalConsumed === 0) {
      statusEl.textContent = "Log a meal or snack to view your educational daily intake progress.";
    } else if (totalConsumed < ref.min_kcal) {
      statusEl.textContent = `${(ref.min_kcal - totalConsumed).toLocaleString()} kcal below the lower educational reference band—nourish comfortably across meals.`;
    } else if (totalConsumed <= ref.max_kcal) {
      fillEl.classList.add("in-range");
      statusEl.textContent = "Within your educational daily energy reference range.";
    } else {
      fillEl.classList.add("above-range");
      statusEl.textContent = `${(totalConsumed - ref.max_kcal).toLocaleString()} kcal above the reference band (educational estimate only; needs vary by day).`;
    }

    clearNode(listEl);
    if (state.calorieLog.length === 0) {
      listEl.appendChild(
        el("div", "empty-state", "No foods logged yet today. Use '+ Log to Calorie Meter' on any food card or add one above.")
      );
      return;
    }

    state.calorieLog.forEach((entry) => {
      const row = el("div", "log-entry");
      const top = el("div", "log-entry-row");
      top.appendChild(el("strong", "", `${entry.name} (${entry.calories} kcal)`));
      const rmBtn = el("button", "log-remove-btn", "Remove");
      rmBtn.type = "button";
      rmBtn.addEventListener("click", () => {
        state.calorieLog = state.calorieLog.filter((item) => item.id !== entry.id);
        saveCalorieLog();
        renderCalorieMeterUI();
      });
      top.appendChild(rmBtn);
      row.appendChild(top);
      row.appendChild(
        el(
          "div",
          "muted-text",
          `${entry.mealSlot.toUpperCase()} · ${entry.portion}x (${entry.servingLabel}) · ${entry.timestamp}`
        )
      );
      listEl.appendChild(row);
    });
  }

  /* ---------- Live Individual Exercise Timer & Step Counter ---------- */
  function getTimerActivityMeta(activityId) {
    const list = state.options?.exercise_timer_activities || [];
    return list.find((a) => a.id === activityId) || { id: activityId, label: "Gentle Walking", steps_per_min: 85 };
  }

  function launchInLiveTimer(activityId, targetMinutes) {
    pauseLiveTimer();
    state.timer.elapsedSeconds = 0;
    state.timer.completedNotified = false;
    state.timer.activityId = activityId || "gentle_walking";
    state.timer.targetSeconds = Math.max(0, (Number(targetMinutes) || 15) * 60);

    document.getElementById("timer-activity-select").value = state.timer.activityId;
    document.getElementById("timer-target-minutes").value = String(Math.round(state.timer.targetSeconds / 60));
    document.getElementById("timer-completion-alert").hidden = true;

    updateTimerMetricsUI();
    activateTab("calculators");
    document.getElementById("live-timer-heading").scrollIntoView({ behavior: "smooth", block: "start" });
    setStatus(`Loaded ${getTimerActivityMeta(state.timer.activityId).label} into Live Exercise Timer.`);
  }

  function updateTimerMetricsUI() {
    const meta = getTimerActivityMeta(state.timer.activityId);
    const elapsed = state.timer.elapsedSeconds;
    const remaining = Math.max(0, state.timer.targetSeconds - elapsed);
    const estSteps = Math.round((elapsed / 60.0) * meta.steps_per_min);

    document.getElementById("timer-elapsed-display").textContent = formatHMS(elapsed);
    document.getElementById("timer-remaining-display").textContent =
      state.timer.targetSeconds > 0 ? formatHMS(remaining) : "Open-ended";
    document.getElementById("timer-steps-display").textContent = String(estSteps);

    const alertBox = document.getElementById("timer-completion-alert");
    if (state.timer.targetSeconds > 0 && elapsed >= state.timer.targetSeconds && !state.timer.completedNotified) {
      state.timer.completedNotified = true;
      alertBox.hidden = false;
      alertBox.textContent = `Target reached (${Math.round(state.timer.targetSeconds / 60)} mins of ${meta.label})! Remember to cool down gently and hydrate.`;
    }
  }

  function startLiveTimer() {
    if (state.timer.running) return;
    state.timer.activityId = document.getElementById("timer-activity-select").value;
    const targetMins = Number(document.getElementById("timer-target-minutes").value) || 0;
    state.timer.targetSeconds = Math.max(0, targetMins * 60);
    state.timer.running = true;

    state.timer.intervalId = window.setInterval(() => {
      state.timer.elapsedSeconds += 1;
      updateTimerMetricsUI();
    }, 1000);
  }

  function pauseLiveTimer() {
    if (state.timer.intervalId) {
      window.clearInterval(state.timer.intervalId);
      state.timer.intervalId = null;
    }
    state.timer.running = false;
  }

  function completeAndLogTimerSession() {
    pauseLiveTimer();
    const meta = getTimerActivityMeta(state.timer.activityId);
    const elapsed = state.timer.elapsedSeconds;
    if (elapsed <= 0) {
      setStatus("Start the timer first before logging a completed session.");
      return;
    }
    const stepsEarned = Math.round((elapsed / 60.0) * meta.steps_per_min);
    state.activityLog.unshift({
      exercise: meta.label,
      durationFormatted: formatHMS(elapsed),
      seconds: elapsed,
      steps: stepsEarned,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    });
    saveActivityLog();
    renderActivityLog();

    state.timer.elapsedSeconds = 0;
    state.timer.completedNotified = false;
    document.getElementById("timer-completion-alert").hidden = true;
    updateTimerMetricsUI();
    setStatus(`Logged ${meta.label} (${formatHMS(elapsed)}, ~${stepsEarned} steps) to Today's Activity Log.`);
  }

  function resetLiveTimer() {
    pauseLiveTimer();
    state.timer.elapsedSeconds = 0;
    state.timer.completedNotified = false;
    document.getElementById("timer-completion-alert").hidden = true;
    updateTimerMetricsUI();
  }

  function renderActivityLog() {
    const container = document.getElementById("activity-log-list");
    clearNode(container);
    if (state.activityLog.length === 0) {
      container.appendChild(
        el("div", "empty-state", "No sessions logged yet today. Start any exercise timer and click 'Complete / Log Session'.")
      );
      return;
    }
    state.activityLog.forEach((entry) => {
      const row = el("div", "log-entry");
      row.appendChild(el("strong", "", `${entry.exercise} · ${entry.timestamp}`));
      row.appendChild(
        el("div", "muted-text", `Time spent: ${entry.durationFormatted} · Est. steps: ${entry.steps}`)
      );
      container.appendChild(row);
    });
  }

  /* ---------- Tab 4: Interactive Daily Food & Fitness Planner ---------- */
  function renderDailyPlannerTab() {
    const dp = state.data.daily_planner;
    if (!dp) return;

    const disc = document.getElementById("planner-disclaimer-banner");
    clearNode(disc);
    disc.appendChild(el("strong", "", "Educational Planner Notice: "));
    disc.appendChild(document.createTextNode(dp.planner_disclaimer));

    const timeline = document.getElementById("planner-timeline-grid");
    clearNode(timeline);
    (dp.schedule || []).forEach((block) => {
      const card = el("article", "item-card");
      card.appendChild(el("span", "slot-kicker", block.time_label));
      const titleEl = el("h3", "", block.title);
      card.appendChild(titleEl);

      const whyEl = el("div", "why-box", `Why this block: ${block.why}`);
      card.appendChild(whyEl);

      if (block.kind === "exercise") {
        const badges = el("div", "badge-row");
        badges.appendChild(el("span", "badge badge-obtainable", `${block.duration_minutes} mins`));
        badges.appendChild(el("span", "badge badge-neutral", `~${block.estimated_steps} steps`));
        card.appendChild(badges);

        const launchBtn = el("button", "btn btn-primary btn-sm", "Start This Block in Timer");
        launchBtn.type = "button";
        launchBtn.addEventListener("click", () => {
          launchInLiveTimer(block.timer_activity_id, block.duration_minutes);
        });
        card.appendChild(launchBtn);
      }

      if (block.swaps && block.swaps.length > 0) {
        const swapRow = el("div", "swap-row");
        const sel = el("select", "swap-select");
        sel.setAttribute("aria-label", `Swap option for ${block.time_label}`);
        block.swaps.forEach((sw, idx) => {
          const opt = el("option", "", sw.name || sw.title);
          opt.value = String(idx);
          sel.appendChild(opt);
        });
        const swapBtn = el("button", "btn btn-outline btn-sm", "Swap");
        swapBtn.type = "button";
        swapBtn.addEventListener("click", () => {
          const chosen = block.swaps[Number(sel.value)];
          if (!chosen) return;
          titleEl.textContent = chosen.name || chosen.title;
          if (chosen.why_recommended) {
            whyEl.textContent = `Why this block: ${chosen.why_recommended}`;
          } else if (chosen.preparation_ideas) {
            whyEl.textContent = `Swapped alternative: ${chosen.preparation_ideas}`;
          }
          if (block.kind === "exercise" && chosen.timer_activity_id) {
            block.timer_activity_id = chosen.timer_activity_id;
            block.duration_minutes = chosen.duration_minutes;
          }
          setStatus(`Updated ${block.time_label} to ${titleEl.textContent}.`);
        });
        swapRow.append(sel, swapBtn);
        card.appendChild(swapRow);
      }

      timeline.appendChild(card);
    });

    const hydCard = document.getElementById("planner-hydration-card");
    clearNode(hydCard);
    hydCard.appendChild(el("h3", "", dp.hydration_reminders.title));
    const hUl = el("ul");
    (dp.hydration_reminders.principles || []).forEach((p) => hUl.appendChild(el("li", "", p)));
    hydCard.appendChild(hUl);

    const sleepCard = document.getElementById("planner-sleep-card");
    clearNode(sleepCard);
    sleepCard.appendChild(el("h3", "", dp.sleep_and_recovery.title));
    const sUl = el("ul");
    (dp.sleep_and_recovery.principles || []).forEach((p) => sUl.appendChild(el("li", "", p)));
    sleepCard.appendChild(sUl);
  }

  /* ---------- Tab 5: Local Explorer & Smart Substitutions ---------- */
  function renderLocalExplorerTab() {
    const le = state.data.local_explorer;
    if (!le) return;

    const banner = document.getElementById("explorer-market-banner");
    clearNode(banner);
    banner.appendChild(el("strong", "", `Explorer Region: ${le.macro_region} · `));
    banner.appendChild(document.createTextNode(le.market_guidance));

    const availGrid = document.getElementById("explorer-available-grid");
    clearNode(availGrid);
    if ((le.user_available_foods || []).length === 0) {
      availGrid.appendChild(
        el("div", "empty-state", "No foods marked available yet. Tick items in 'Foods Near You' above to highlight them here.")
      );
    } else {
      le.user_available_foods.forEach((f) => availGrid.appendChild(createExplorerCard(f, true)));
    }

    const regGrid = document.getElementById("explorer-regional-grid");
    clearNode(regGrid);
    if ((le.typical_regional_examples || []).length === 0) {
      regGrid.appendChild(
        el("div", "empty-state", "Strict 'Only use foods I selected' mode is active—uncheck it or select more items to see typical regional examples.")
      );
    } else {
      le.typical_regional_examples.forEach((f) => regGrid.appendChild(createExplorerCard(f, false)));
    }

    const subsGrid = document.getElementById("substitutions-grid");
    clearNode(subsGrid);
    (le.smart_substitutions || []).forEach((sub) => {
      const card = el("article", "item-card");
      card.appendChild(createFoodVisual("substitution", `${sub.local_alternative} local substitution visual`));
      card.appendChild(el("span", "slot-kicker", `Instead of: ${sub.unavailable_or_costly}`));
      card.appendChild(el("h3", "", `Try Local: ${sub.local_alternative}`));
      card.appendChild(el("div", "why-box", sub.nutritional_comparison));
      card.appendChild(el("p", "muted-text", `Practical tip: ${sub.practical_tip}`));
      subsGrid.appendChild(card);
    });
  }

  function createExplorerCard(food, isUserAvail) {
    const card = el("article", "item-card");
    card.appendChild(createFoodVisual(food.id || "custom", `${food.name} visual`));
    card.appendChild(el("h3", "", food.name));
    if (food.local_names) card.appendChild(el("div", "muted-text", food.local_names));
    const badges = el("div", "badge-row");
    badges.appendChild(
      el("span", isUserAvail ? "badge badge-obtainable" : "badge badge-regional", food.provenance_label)
    );
    if (food.budget_tier) {
      badges.appendChild(el("span", "badge badge-neutral", food.budget_tier.replace("_", " ")));
    }
    if (food.approx_calories) {
      badges.appendChild(el("span", "badge badge-neutral", `~${food.approx_calories} kcal`));
    }
    card.appendChild(badges);
    card.appendChild(el("div", "why-box", food.why_in_explorer));
    if (food.preparation_ideas) card.appendChild(el("p", "", `Prep: ${food.preparation_ideas}`));

    const actionRow = el("div", "card-action-row");
    const logBtn = el("button", "btn btn-secondary btn-sm", "+ Log to Calorie Meter");
    logBtn.type = "button";
    logBtn.addEventListener("click", () => {
      const slot = (food.meal_slots && food.meal_slots[0]) || "lunch";
      logFoodToCalorieMeter({
        name: food.name,
        calories: food.approx_calories || 200,
        mealSlot: slot,
        portion: 1,
        servingLabel: food.serving_label || "1 serving",
      });
    });
    actionRow.appendChild(logBtn);
    card.appendChild(actionRow);
    return card;
  }

  /* ---------- Tab 6: 11 Health-Need Guides ---------- */
  function renderEducationTab() {
    const ed = state.education;
    if (!ed) return;

    const bGrid = document.getElementById("education-boundaries-grid");
    clearNode(bGrid);
    [
      { data: ed.boundaries?.educational_wellness_scope, cls: "boundary-card" },
      { data: ed.boundaries?.medically_supervised_scope, cls: "boundary-card clinical" },
    ].forEach(({ data, cls }) => {
      if (!data) return;
      const box = el("article", cls);
      box.appendChild(el("h3", "", data.heading));
      const ul = el("ul");
      (data.items || []).forEach((t) => ul.appendChild(el("li", "", t)));
      box.appendChild(ul);
      bGrid.appendChild(box);
    });

    const pillsWrap = document.getElementById("health-topic-pills");
    clearNode(pillsWrap);
    (ed.health_need_guides || []).forEach((guide) => {
      const btn = el(
        "button",
        guide.id === state.activeHealthTopicId ? "topic-pill active" : "topic-pill",
        guide.title
      );
      btn.type = "button";
      btn.addEventListener("click", () => {
        state.activeHealthTopicId = guide.id;
        renderEducationTab();
      });
      pillsWrap.appendChild(btn);
    });

    const detailBox = document.getElementById("health-topic-detail");
    clearNode(detailBox);
    const active = (ed.health_need_guides || []).find((g) => g.id === state.activeHealthTopicId) || ed.health_need_guides[0];
    if (active) {
      detailBox.appendChild(el("h3", "", active.title));
      detailBox.appendChild(el("p", "", active.public_health_focus));
      detailBox.appendChild(el("div", "why-box", `Typical Local Food Examples: ${active.practical_local_examples}`));
      detailBox.appendChild(el("p", "muted-text", `Safety & Hygiene Note: ${active.food_safety_notes}`));
      detailBox.appendChild(el("div", "item-clinical-note", active.clinical_warning));
    }

    const spGrid = document.getElementById("safety-principles-grid");
    clearNode(spGrid);
    (ed.safety_principles || []).forEach((p) => {
      const card = el("article", "item-card");
      card.appendChild(el("h3", "", p.title));
      card.appendChild(el("p", "muted-text", p.detail));
      spGrid.appendChild(card);
    });
  }

  /* ---------- Tabs & Geolocation ---------- */
  function activateTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach((b) => {
      const active = b.dataset.tab === tabName;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", String(active));
    });
    document.querySelectorAll(".tab-panel").forEach((p) => {
      const active = p.id === `panel-${tabName}`;
      p.hidden = !active;
      p.classList.toggle("active", active);
    });
  }

  function handleExplicitLocationClick() {
    const geoStatus = document.getElementById("geo-status");
    if (!("geolocation" in navigator)) {
      geoStatus.textContent = "Browser geolocation unavailable; please select manually.";
      return;
    }
    geoStatus.textContent = "Requesting browser location permission...";
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const result = await fetchJSON("/api/location/resolve", {
            method: "POST",
            body: JSON.stringify({
              latitude: pos.coords.latitude,
              longitude: pos.coords.longitude,
            }),
          });
          state.preferences.location = result.location || {};
          syncFormFromPrefs();
          geoStatus.textContent = result.message || "Region updated.";
        } catch (_err) {
          geoStatus.textContent = "Could not resolve coordinates; please select manually.";
        }
      },
      () => {
        geoStatus.textContent = "Location permission declined; manual selection remains ready.";
      },
      { enableHighAccuracy: false, timeout: 8000 }
    );
  }

  /* ---------- Event Wiring ---------- */
  function bindEvents() {
    const panel = document.getElementById("profile-panel");
    const toggleBtn = document.getElementById("toggle-profile-btn");
    toggleBtn.addEventListener("click", () => {
      panel.hidden = !panel.hidden;
      toggleBtn.setAttribute("aria-expanded", String(!panel.hidden));
    });

    document.getElementById("use-location-btn").addEventListener("click", handleExplicitLocationClick);

    document.getElementById("loc-country").addEventListener("change", (e) => {
      populateStates(e.target.value);
      populateDistricts(e.target.value, "");
      populateCities(e.target.value, "", "");
    });
    document.getElementById("loc-state").addEventListener("change", (e) => {
      const c = document.getElementById("loc-country").value;
      populateDistricts(c, e.target.value);
      populateCities(c, e.target.value, "");
    });
    document.getElementById("loc-district").addEventListener("change", (e) => {
      const c = document.getElementById("loc-country").value;
      const s = document.getElementById("loc-state").value;
      populateCities(c, s, e.target.value);
    });

    document.getElementById("pref-diet").addEventListener("change", refreshAvailableFoodsChecklist);
    document.getElementById("allergens-group").addEventListener("change", refreshAvailableFoodsChecklist);

    const addCustomFood = () => {
      const inp = document.getElementById("custom-local-food");
      const val = inp.value.trim();
      if (!val) return;
      if (!state.preferences.custom_available_foods.includes(val)) {
        state.preferences.custom_available_foods.push(val);
      }
      inp.value = "";
      renderCustomFoodTags();
    };
    document.getElementById("add-local-food-btn").addEventListener("click", addCustomFood);
    document.getElementById("custom-local-food").addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        addCustomFood();
      }
    });

    // Primary actions
    document.getElementById("btn-gen-food").addEventListener("click", async () => {
      await refreshAllRecommendations(true);
      activateTab("food");
      setStatus("Educational Food Guide generated for your profile.");
    });
    document.getElementById("btn-gen-exercise").addEventListener("click", async () => {
      await refreshAllRecommendations(true);
      activateTab("exercise");
      setStatus("Safety-First Exercise Guide generated for your profile.");
    });
    document.getElementById("btn-build-planner").addEventListener("click", async () => {
      await refreshAllRecommendations(true);
      activateTab("planner");
      setStatus("Interactive Daily Food & Fitness Planner built.");
    });

    const resetAll = async () => {
      try {
        window.localStorage.removeItem(PREFS_STORAGE_KEY);
      } catch (_err) {
        // ignore
      }
      await fetchJSON("/api/preferences", { method: "DELETE" });
      state.preferences = defaultPreferences();
      syncFormFromPrefs();
      await refreshAllRecommendations(false);
      setStatus("Preferences reset to clean optional defaults.");
    };
    document.getElementById("reset-prefs-btn").addEventListener("click", resetAll);
    document.getElementById("btn-edit-reset").addEventListener("click", () => {
      panel.hidden = false;
      toggleBtn.setAttribute("aria-expanded", "true");
      panel.scrollIntoView({ behavior: "smooth" });
    });

    document.getElementById("skip-all-btn").addEventListener("click", async () => {
      state.preferences = { ...defaultPreferences(), skipped_profile: true };
      syncFormFromPrefs();
      panel.hidden = true;
      toggleBtn.setAttribute("aria-expanded", "false");
      await refreshAllRecommendations(false);
      setStatus("Showing general educational guidance (all personal fields skipped).");
    });

    // BMI unit toggle & submit
    document.getElementById("bmi-unit").addEventListener("change", (e) => {
      const imp = e.target.value === "imperial";
      document.getElementById("bmi-metric-fields").hidden = imp;
      document.getElementById("bmi-imperial-fields").hidden = !imp;
    });
    document.getElementById("bmi-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      await runBMICalculator();
      await runCalorieCalculator();
      setStatus("Educational BMI & Daily Energy references calculated (not stored on server).");
    });
    document.getElementById("bmi-clear-btn").addEventListener("click", async () => {
      ["bmi-weight-kg", "bmi-height-cm", "bmi-weight-lbs", "bmi-height-ft", "bmi-height-in"].forEach((id) => {
        document.getElementById(id).value = "";
      });
      await runBMICalculator();
      await runCalorieCalculator();
    });

    document.getElementById("duration-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      await runDurationCalculator();
      setStatus("Step & Exercise Duration reference updated.");
    });

    // Calorie Meter & Food Log controls
    document.getElementById("calorie-ref-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      await runCalorieCalculator();
      setStatus("Educational daily energy reference updated.");
    });
    ["cal-gender", "cal-occupation", "cal-health-condition", "pref-age-group"].forEach((id) => {
      const node = document.getElementById(id);
      if (node) {
        node.addEventListener("change", () => {
          runCalorieCalculator();
        });
      }
    });
    document.getElementById("health-contexts-group").addEventListener("change", () => {
      runCalorieCalculator();
    });
    document.getElementById("pref-activity-level").addEventListener("change", (e) => {
      const calOcc = document.getElementById("cal-occupation");
      if (calOcc && ["sedentary", "light", "moderate", "heavy_active"].includes(e.target.value)) {
        calOcc.value = e.target.value;
      }
      runCalorieCalculator();
    });

    document.getElementById("calorie-log-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const customName = document.getElementById("cal-custom-name").value.trim();
      const customKcal = Number(document.getElementById("cal-custom-kcal").value);
      const mealSlot = document.getElementById("cal-meal-slot").value;
      const portion = Number(document.getElementById("cal-portion-select").value) || 1;

      if (customName && customKcal > 0) {
        logFoodToCalorieMeter({
          name: customName,
          calories: customKcal,
          mealSlot,
          portion,
          servingLabel: "custom serving",
        });
        document.getElementById("cal-custom-name").value = "";
        document.getElementById("cal-custom-kcal").value = "";
        return;
      }

      const foodId = document.getElementById("cal-food-select").value;
      const foodObj = (state.options?.catalog_foods || []).find((f) => f.id === foodId);
      if (!foodObj) {
        setStatus("Select a regional food or enter a custom food name and calories.");
        return;
      }
      logFoodToCalorieMeter({
        name: foodObj.name,
        calories: foodObj.approx_calories || 200,
        mealSlot,
        portion,
        servingLabel: foodObj.serving_label || "1 serving",
      });
    });

    document.getElementById("clear-calorie-log-btn").addEventListener("click", () => {
      state.calorieLog = [];
      saveCalorieLog();
      renderCalorieMeterUI();
      setStatus("Cleared today's calorie food log.");
    });

    // Live timer controls
    document.getElementById("timer-activity-select").addEventListener("change", (e) => {
      state.timer.activityId = e.target.value;
      updateTimerMetricsUI();
    });
    document.getElementById("timer-target-minutes").addEventListener("change", (e) => {
      state.timer.targetSeconds = Math.max(0, (Number(e.target.value) || 0) * 60);
      state.timer.completedNotified = false;
      updateTimerMetricsUI();
    });
    document.getElementById("timer-start-btn").addEventListener("click", startLiveTimer);
    document.getElementById("timer-pause-btn").addEventListener("click", pauseLiveTimer);
    document.getElementById("timer-complete-btn").addEventListener("click", completeAndLogTimerSession);
    document.getElementById("timer-reset-btn").addEventListener("click", resetLiveTimer);
    document.getElementById("clear-activity-log-btn").addEventListener("click", () => {
      state.activityLog = [];
      saveActivityLog();
      renderActivityLog();
      setStatus("Cleared today's exercise activity log.");
    });

    // Tabs navigation
    const tabs = Array.from(document.querySelectorAll(".tab-btn"));
    tabs.forEach((btn, idx) => {
      btn.addEventListener("click", () => activateTab(btn.dataset.tab));
      btn.addEventListener("keydown", (e) => {
        if (e.key === "ArrowRight") {
          const next = tabs[(idx + 1) % tabs.length];
          next.focus();
          activateTab(next.dataset.tab);
        } else if (e.key === "ArrowLeft") {
          const prev = tabs[(idx - 1 + tabs.length) % tabs.length];
          prev.focus();
          activateTab(prev.dataset.tab);
        }
      });
    });
  }

  /* ---------- Platform Enhancements: 14-Card Grid, Pregnancy Tabs, A11y & Navigation ---------- */
  const HEALTH_CATEGORIES_14 = [
    {
      id: "pregnancy_care",
      title: "Pregnancy Care",
      group: "life_stages",
      accent: "#e11d48",
      icon: "heart-handshake",
      summary: "Food-safe cooked meals, folate/iron-rich regional foods, and obstetric-cleared gentle movement.",
      detail: "Highlights freshly cooked home meals, avoiding unpasteurized or raw items, and consulting your obstetrician for antenatal supplements and safe activity.",
      targetSection: "#pregnancy-care",
      lifestyle: "pregnant_people",
      healthTopic: "pregnancy",
    },
    {
      id: "athlete_health",
      title: "Athlete Health",
      group: "life_stages",
      accent: "#2563eb",
      icon: "trophy",
      summary: "Energy-dense whole grains, pulses, hydration pacing, strength conditioning, and recovery sleep.",
      detail: "Focuses on steady carbohydrate-protein pairing (ragi, bajra, dal, sattu, eggs/fish where taken), heat hydration, and rest days—never unverified powders.",
      targetSection: "#athlete-health",
      lifestyle: "athletes",
      healthTopic: "sports_nutrition",
    },
    {
      id: "child_health",
      title: "Child Health",
      group: "life_stages",
      accent: "#087f8c",
      icon: "smile",
      summary: "Colorful family meals, active play, iron/calcium-rich staples, and pediatric growth-chart care.",
      detail: "Supports joyful eating habits and active play without adult dieting. Growth assessments belong with a pediatrician.",
      lifestyle: "children",
      healthTopic: "childhood_growth",
      tab: "food",
    },
    {
      id: "womens_health",
      title: "Women's Health",
      group: "life_stages",
      accent: "#db2777",
      icon: "sparkles",
      summary: "Iron-rich leafy greens, vitamin C pairing, bone-supportive calcium, and lifelong strength.",
      detail: "Pairs iron-rich pulses and greens with citrus/amla for absorption, plus ragi, sesame, and safe sunlight/weight-bearing movement.",
      lifestyle: "homemakers",
      healthTopic: "anaemia_awareness",
      tab: "health",
    },
    {
      id: "mens_health",
      title: "Men's Health",
      group: "life_stages",
      accent: "#1d4ed8",
      icon: "shield-check",
      summary: "Heart-friendly fiber, balanced work-day energy, stress recovery, and regular movement.",
      detail: "Encourages whole grains, pulses, vegetables, brisk walking or strength work, and routine preventive checkups.",
      lifestyle: "office_workers",
      healthTopic: "heart_health",
      tab: "exercise",
    },
    {
      id: "senior_health",
      title: "Senior Citizen Health",
      group: "life_stages",
      accent: "#0f766e",
      icon: "sun",
      summary: "Easy-to-digest nourishing meals, hydration reminders, balance exercises, and joint comfort.",
      detail: "Prioritizes gentle mobility, chair-supported strength, softer cooked dals/khichdi/curd, and regular medication-aware clinical checkups.",
      lifestyle: "elderly_people",
      healthTopic: "healthy_ageing",
      tab: "exercise",
    },
    {
      id: "mental_health",
      title: "Mental Health",
      group: "wellness",
      accent: "#7c3aed",
      icon: "brain",
      summary: "Restorative sleep hygiene, mindful breathing, outdoor walking, and compassionate self-care.",
      detail: "Highlights regular meal rhythms, screen wind-down, social connection, and seeking qualified mental health professionals when overwhelmed.",
      tab: "planner",
    },
    {
      id: "heart_health",
      title: "Heart Health",
      group: "conditions",
      accent: "#dc2626",
      icon: "heart-pulse",
      summary: "Moderate salt awareness, fiber-rich millets & vegetables, and steady aerobic movement.",
      detail: "Supports whole-food cooking with less excess salt and fried fats, alongside physician-guided blood pressure and lipid monitoring.",
      healthTopic: "heart_health",
      tab: "health",
    },
    {
      id: "diabetes_awareness",
      title: "Diabetes Awareness",
      group: "conditions",
      accent: "#d97706",
      icon: "droplets",
      summary: "Balanced portion pairing (fiber + protein + whole grain) and post-meal gentle walking.",
      detail: "General literacy only: never replaces blood-sugar monitoring, prescribed medications, or a Registered Dietitian.",
      healthTopic: "diabetes_education",
      tab: "health",
    },
    {
      id: "nutrition",
      title: "Nutrition",
      group: "wellness",
      accent: "#20a879",
      icon: "apple",
      summary: "ICMR-NIN / WHO balanced plate principles using affordable local Indian staples.",
      detail: "Combines seasonal vegetables, whole grains/millets, dals/pulses, and safe hydration tailored to your kitchen and budget.",
      healthTopic: "general_healthy_eating",
      tab: "food",
    },
    {
      id: "fitness_exercise",
      title: "Fitness and Exercise",
      group: "wellness",
      accent: "#2563eb",
      icon: "dumbbell",
      summary: "Warm-up, main movement, cool-down, step equivalents, and live exercise timer.",
      detail: "Adapts to small indoor spaces, no-equipment routines, joint-sensitive options, and seated/adapted mobility.",
      tab: "exercise",
    },
    {
      id: "infectious_diseases",
      title: "Infectious Diseases",
      group: "conditions",
      accent: "#087f8c",
      icon: "shield-alert",
      summary: "Safe drinking water, food hygiene, handwashing, and timely medical evaluation for fever.",
      detail: "Emphasizes thorough cooking, clean produce washing, safe water storage, and prompt clinical care for persistent symptoms.",
      tab: "health",
      healthTopic: "general_healthy_eating",
    },
    {
      id: "indian_food_explorer",
      title: "Indian Food Explorer",
      group: "wellness",
      accent: "#059669",
      icon: "map-pin",
      summary: "South, North, East, West & Northeast Indian staples plus honest smart substitutions.",
      detail: "Distinguishes foods you confirm as available near you from typical regional examples—without invented prices.",
      tab: "explorer",
    },
    {
      id: "preventive_healthcare",
      title: "Preventive Healthcare",
      group: "conditions",
      accent: "#0284c7",
      icon: "stethoscope",
      summary: "Routine screenings, vaccinations, sleep, hydration, and early clinical checkups.",
      detail: "Encourages proactive partnership with qualified physicians and public-health clinics before symptoms escalate.",
      tab: "calculators",
    },
  ];

  const PREGNANCY_TRIMESTERS = {
    t1: {
      title: "1st Trimester (Weeks 1–12): Gentle Nourishment & Hydration",
      nutrition: "Small, frequent freshly cooked meals (idli, khichdi, dal-rice, roasted chana, seasonal fruit) to ease nausea, plus folate-rich greens and obstetric-prescribed folic acid.",
      movement: "Light, conversational walking and gentle posture/breathing if cleared by your obstetrician.",
      reminder: "Clinical Reminder: Schedule early antenatal visits and verify all supplements with your obstetrician.",
    },
    t2: {
      title: "2nd Trimester (Weeks 13–27): Iron, Calcium & Steady Energy",
      nutrition: "Focus on iron-rich dals/greens paired with vitamin C (lemon/amla/guava), pasteurized curd/chaas or ragi for calcium, and thoroughly cooked proteins.",
      movement: "Comfortable daily walks, gentle prenatal mobility, and avoiding overheating or supine strain.",
      reminder: "Clinical Reminder: Follow routine antenatal screening (including haemoglobin & glucose checks) with your doctor.",
    },
    t3: {
      title: "3rd Trimester (Weeks 28–40): Smaller Frequent Meals & Comfort",
      nutrition: "Fiber-rich whole grains, cooked vegetables, adequate safe water, and smaller evenly spaced meals to support comfort and baby growth.",
      movement: "Short gentle walks, ankle/calf mobility, and seated relaxation as cleared by your obstetric team.",
      reminder: "Clinical Reminder: Stop movement immediately and seek care upon dizziness, contractions, bleeding, or swelling.",
    },
    pp: {
      title: "Postpartum & Breastfeeding: Rest, Hydration & Maternal Recovery",
      nutrition: "Extra nourishing home meals (dal, khichdi, ragi, milk/curd if dairy-inclusive, nuts/seeds, seasonal produce) and steady hydration.",
      movement: "Gradual return to gentle walking and pelvic/posture awareness only after medical clearance.",
      reminder: "Clinical Reminder: Attend postnatal follow-ups and consult a Registered Dietitian or doctor for recovery needs.",
    },
  };

  const UI_TRANSLATIONS = {
    en: {
      nav_home: "Home",
      nav_about: "About",
      nav_topics: "Health Topics ▾",
      nav_pregnancy: "Pregnancy",
      nav_athlete: "Athlete Health",
      nav_nutrition: "Nutrition",
      nav_fitness: "Fitness",
      nav_guide: "Food & Fitness Guide",
      nav_contact: "Contact",
      hero_title: "Better Health Begins With Better Awareness.",
      hero_subtitle: "Explore health education, nutrition, fitness and lifestyle guidance designed for every stage of life.",
      cta_explore_topics: "Explore Health Topics",
      cta_discover_food_fitness: "Discover My Food and Fitness",
      categories_heading: "14 Essential Health & Lifestyle Categories",
      showcase_title: "Discover What Your Body Needs.",
      showcase_subtitle: "Explore educational food and exercise suggestions based on your location, lifestyle, food habits and local availability.",
    },
    hi: {
      nav_home: "होम",
      nav_about: "परिचय",
      nav_topics: "स्वास्थ्य विषय ▾",
      nav_pregnancy: "गर्भावस्था",
      nav_athlete: "खिलाड़ी स्वास्थ्य",
      nav_nutrition: "पोषण",
      nav_fitness: "फिटनेस",
      nav_guide: "भोजन और फिटनेस गाइड",
      nav_contact: "संपर्क",
      hero_title: "बेहतर स्वास्थ्य की शुरुआत बेहतर जागरूकता से होती है।",
      hero_subtitle: "जीवन के हर चरण के लिए स्वास्थ्य शिक्षा, पोषण, फिटनेस और जीवनशैली मार्गदर्शन देखें।",
      cta_explore_topics: "स्वास्थ्य विषय देखें",
      cta_discover_food_fitness: "मेरा भोजन और फिटनेस जानें",
      categories_heading: "14 आवश्यक स्वास्थ्य और जीवनशैली श्रेणियाँ",
      showcase_title: "जानें आपके शरीर को क्या चाहिए।",
      showcase_subtitle: "अपने स्थान, जीवनशैली, खान-पान और स्थानीय उपलब्धता के अनुसार शैक्षिक भोजन और व्यायाम सुझाव देखें।",
    },
    bn: {
      nav_home: "হোম",
      nav_about: "পরিচিতি",
      nav_topics: "স্বাস্থ্য বিষয় ▾",
      nav_pregnancy: "গর্ভাবস্থা",
      nav_athlete: "ক্রীড়াবিদ স্বাস্থ্য",
      nav_nutrition: "পুষ্টি",
      nav_fitness: "ফিটনেস",
      nav_guide: "খাদ্য ও ফিটনেস গাইড",
      nav_contact: "যোগাযোগ",
      hero_title: "সঠিক সচেতনতা থেকেই শুরু হয় সুস্থ জীবন।",
      hero_subtitle: "জীবনের প্রতিটি ধাপের জন্য স্বাস্থ্য শিক্ষা, পুষ্টি, ফিটনেস এবং জীবনযাত্রার নির্দেশনা জানুন।",
      cta_explore_topics: "স্বাস্থ্য বিষয় দেখুন",
      cta_discover_food_fitness: "আমার খাদ্য ও ফিটনেস জানুন",
      categories_heading: "১৪টি প্রয়োজনীয় স্বাস্থ্য ও জীবনধারা বিভাগ",
      showcase_title: "আপনার শরীরের কী প্রয়োজন তা জানুন।",
      showcase_subtitle: "আপনার অবস্থান, জীবনধারা, খাদ্যাভ্যাস এবং স্থানীয় প্রাপ্যতার উপর ভিত্তি করে শিক্ষামূলক খাদ্য ও ব্যায়ামের পরামর্শ দেখুন।",
    },
    ta: {
      nav_home: "முகப்பு",
      nav_about: "எங்களைப் பற்றி",
      nav_topics: "சுகாதார தலைப்புகள் ▾",
      nav_pregnancy: "கர்ப்பகால பராமரிப்பு",
      nav_athlete: "விளையாட்டு நலம்",
      nav_nutrition: "ஊட்டச்சத்து",
      nav_fitness: "உடற்பயிற்சி",
      nav_guide: "உணவு மற்றும் உடற்பயிற்சி",
      nav_contact: "தொடர்பு",
      hero_title: "சிறந்த ஆரோக்கியம் சிறந்த விழிப்புணர்வோடு தொடங்குகிறது.",
      hero_subtitle: "வாழ்க்கையின் ஒவ்வொரு நிலைக்கும் ஏற்ற சுகாதார கல்வி, ஊட்டச்சத்து மற்றும் உடற்பயிற்சி வழிகாட்டுதலை அறியுங்கள்.",
      cta_explore_topics: "சுகாதார தலைப்புகளை காண்க",
      cta_discover_food_fitness: "என் உணவு மற்றும் உடற்பயிற்சி",
      categories_heading: "14 முக்கிய சுகாதார மற்றும் வாழ்க்கைமுறை பிரிவுகள்",
      showcase_title: "உங்கள் உடலுக்கு என்ன தேவை என்பதை அறியுங்கள்.",
      showcase_subtitle: "உங்கள் இடம், வாழ்க்கைமுறை, உணவுப் பழக்கம் மற்றும் உள்ளூர் கிடைப்பதற்கு ஏற்ப கல்வி உணவு மற்றும் உடற்பயிற்சி பரிந்துரைகளைப் பாருங்கள்.",
    },
  };

  let currentCategoryFilter = "all";
  let currentSearchQuery = "";

  function renderHealthCategoriesGrid() {
    const grid = document.getElementById("health-categories-grid");
    const emptyEl = document.getElementById("health-categories-empty");
    if (!grid) return;
    clearNode(grid);

    const q = currentSearchQuery.trim().toLowerCase();
    const filtered = HEALTH_CATEGORIES_14.filter((cat) => {
      const matchGroup = currentCategoryFilter === "all" || cat.group === currentCategoryFilter;
      const matchQuery =
        !q ||
        cat.title.toLowerCase().includes(q) ||
        cat.summary.toLowerCase().includes(q) ||
        cat.detail.toLowerCase().includes(q);
      return matchGroup && matchQuery;
    });

    if (emptyEl) emptyEl.hidden = filtered.length > 0;

    filtered.forEach((cat) => {
      const card = el("article", "category-card");
      card.style.setProperty("--cat-accent", cat.accent);

      const head = el("div", "category-card-head");
      const iconBox = el("span", "category-icon-box");
      iconBox.setAttribute("aria-hidden", "true");
      const iconEl = el("i");
      iconEl.setAttribute("data-lucide", cat.icon);
      iconBox.appendChild(iconEl);

      const badge = el("span", "badge badge-neutral", cat.group.replace("_", " "));
      head.append(iconBox, badge);
      card.appendChild(head);

      card.appendChild(el("h3", "", cat.title));
      card.appendChild(el("p", "muted-text", cat.summary));

      const detailBox = el("div", "category-detail-panel", cat.detail);
      detailBox.hidden = true;
      card.appendChild(detailBox);

      const actions = el("div", "category-card-actions");
      const toggleBtn = el("button", "btn btn-ghost btn-sm", "Read More");
      toggleBtn.type = "button";
      toggleBtn.setAttribute("aria-expanded", "false");
      toggleBtn.addEventListener("click", () => {
        const nextOpen = detailBox.hidden;
        detailBox.hidden = !nextOpen;
        toggleBtn.setAttribute("aria-expanded", String(nextOpen));
        toggleBtn.textContent = nextOpen ? "Hide Details" : "Read More";
      });

      const exploreBtn = el("button", "btn btn-primary btn-sm", "Explore");
      exploreBtn.type = "button";
      exploreBtn.addEventListener("click", async () => {
        if (cat.targetSection) {
          document.querySelector(cat.targetSection)?.scrollIntoView({ behavior: "smooth" });
          return;
        }
        if (cat.lifestyle) {
          const lsSel = document.getElementById("pref-lifestyle");
          if (lsSel) lsSel.value = cat.lifestyle;
          await refreshAllRecommendations(true);
        }
        if (cat.healthTopic) {
          state.activeHealthTopicId = cat.healthTopic;
          renderEducationTab();
        }
        if (cat.tab) {
          activateTab(cat.tab);
        }
        document.getElementById("interactive-workspace")?.scrollIntoView({ behavior: "smooth" });
        showToast(`Opened ${cat.title} guidance.`);
      });

      actions.append(toggleBtn, exploreBtn);
      card.appendChild(actions);
      grid.appendChild(card);
    });

    if (window.lucide && typeof window.lucide.createIcons === "function") {
      window.lucide.createIcons();
    }
  }

  function renderPregnancyTrimester(key) {
    const card = document.getElementById("trimester-detail-card");
    if (!card) return;
    const data = PREGNANCY_TRIMESTERS[key] || PREGNANCY_TRIMESTERS.t1;
    clearNode(card);
    card.appendChild(el("h3", "", data.title));
    card.appendChild(el("p", "", `Nutrition Focus: ${data.nutrition}`));
    card.appendChild(el("p", "", `Safe Movement: ${data.movement}`));
    card.appendChild(el("div", "item-clinical-note", data.reminder));
  }

  function applyLanguage(lang) {
    const dict = UI_TRANSLATIONS[lang] || UI_TRANSLATIONS.en;
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const key = node.getAttribute("data-i18n");
      if (dict[key]) node.textContent = dict[key];
    });
  }

  function initPlatformEnhancements() {
    renderHealthCategoriesGrid();
    renderPregnancyTrimester("t1");

    // Category filter pills
    document.querySelectorAll(".filter-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        document.querySelectorAll(".filter-pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        currentCategoryFilter = pill.dataset.catFilter || "all";
        renderHealthCategoriesGrid();
      });
    });

    // Global search bar
    const searchInput = document.getElementById("global-search-input");
    if (searchInput) {
      searchInput.addEventListener("input", (e) => {
        currentSearchQuery = e.target.value || "";
        renderHealthCategoriesGrid();
      });
    }

    // Mobile drawer & Health Topics dropdown
    const mobileBtn = document.getElementById("mobile-menu-toggle");
    const navDrawer = document.getElementById("primary-nav-drawer");
    if (mobileBtn && navDrawer) {
      mobileBtn.addEventListener("click", () => {
        const isOpen = navDrawer.classList.toggle("open");
        mobileBtn.setAttribute("aria-expanded", String(isOpen));
      });
      navDrawer.querySelectorAll("a").forEach((a) => {
        a.addEventListener("click", () => {
          navDrawer.classList.remove("open");
          mobileBtn.setAttribute("aria-expanded", "false");
        });
      });
    }

    const dropBtn = document.querySelector(".nav-dropdown-btn");
    const dropMenu = document.getElementById("health-topics-menu");
    if (dropBtn && dropMenu) {
      dropBtn.addEventListener("click", () => {
        const nextOpen = dropMenu.hidden;
        dropMenu.hidden = !nextOpen;
        dropBtn.setAttribute("aria-expanded", String(nextOpen));
      });
      dropMenu.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => {
          dropMenu.hidden = true;
          dropBtn.setAttribute("aria-expanded", "false");
          if (link.dataset.topicFilter) {
            currentCategoryFilter = link.dataset.topicFilter;
            document.querySelectorAll(".filter-pill").forEach((p) => {
              p.classList.toggle("active", p.dataset.catFilter === currentCategoryFilter);
            });
            renderHealthCategoriesGrid();
          }
          if (link.dataset.jumpTab) {
            activateTab(link.dataset.jumpTab);
          }
        });
      });
    }

    // Pregnancy trimester tabs & profile launchers
    document.querySelectorAll(".trimester-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        document.querySelectorAll(".trimester-tab").forEach((t) => {
          t.classList.remove("active");
          t.setAttribute("aria-selected", "false");
        });
        tab.classList.add("active");
        tab.setAttribute("aria-selected", "true");
        renderPregnancyTrimester(tab.dataset.trimester);
      });
    });

    document.getElementById("pregnancy-apply-profile-btn")?.addEventListener("click", async () => {
      const lsSel = document.getElementById("pref-lifestyle");
      if (lsSel) lsSel.value = "pregnant_people";
      await refreshAllRecommendations(true);
      activateTab("food");
      document.getElementById("interactive-workspace")?.scrollIntoView({ behavior: "smooth" });
      showToast("Loaded Pregnancy educational guidance.");
    });

    document.getElementById("athlete-apply-profile-btn")?.addEventListener("click", async () => {
      const lsSel = document.getElementById("pref-lifestyle");
      if (lsSel) lsSel.value = "athletes";
      await refreshAllRecommendations(true);
      activateTab("exercise");
      document.getElementById("interactive-workspace")?.scrollIntoView({ behavior: "smooth" });
      showToast("Loaded Athlete training & nutrition guidance.");
    });

    // Showcase launchers
    document.getElementById("showcase-launch-food")?.addEventListener("click", () => {
      activateTab("food");
      document.getElementById("interactive-workspace")?.scrollIntoView({ behavior: "smooth" });
    });
    document.getElementById("showcase-launch-fitness")?.addEventListener("click", () => {
      activateTab("exercise");
      document.getElementById("interactive-workspace")?.scrollIntoView({ behavior: "smooth" });
    });

    // Accessibility: Font Size, High Contrast, Language, Read-Aloud
    let fontPct = 100;
    try {
      fontPct = Number(window.localStorage.getItem("mahadev_font_pct")) || 100;
      if (window.localStorage.getItem("mahadev_high_contrast") === "1") {
        document.body.classList.add("high-contrast");
        document.getElementById("contrast-toggle-btn")?.setAttribute("aria-pressed", "true");
      }
    } catch (_err) {
      // ignore
    }
    document.documentElement.style.fontSize = `${fontPct}%`;

    const setFontPct = (next) => {
      fontPct = Math.max(88, Math.min(120, next));
      document.documentElement.style.fontSize = `${fontPct}%`;
      try {
        window.localStorage.setItem("mahadev_font_pct", String(fontPct));
      } catch (_err) {
        // ignore
      }
    };
    document.getElementById("font-dec-btn")?.addEventListener("click", () => setFontPct(fontPct - 6));
    document.getElementById("font-reset-btn")?.addEventListener("click", () => setFontPct(100));
    document.getElementById("font-inc-btn")?.addEventListener("click", () => setFontPct(fontPct + 6));

    document.getElementById("contrast-toggle-btn")?.addEventListener("click", (e) => {
      const active = document.body.classList.toggle("high-contrast");
      e.currentTarget.setAttribute("aria-pressed", String(active));
      try {
        window.localStorage.setItem("mahadev_high_contrast", active ? "1" : "0");
      } catch (_err) {
        // ignore
      }
    });

    document.getElementById("ui-language-select")?.addEventListener("change", (e) => {
      applyLanguage(e.target.value);
      showToast("Updated interface labels.");
    });

    const readBtn = document.getElementById("read-aloud-btn");
    if (readBtn) {
      readBtn.addEventListener("click", () => {
        if (!("speechSynthesis" in window)) {
          showToast("Read-Aloud is not supported in this browser.");
          return;
        }
        if (window.speechSynthesis.speaking) {
          window.speechSynthesis.cancel();
          readBtn.setAttribute("aria-pressed", "false");
          readBtn.textContent = "Read Aloud";
          return;
        }
        const heroTitle = document.getElementById("hero-heading")?.textContent || "";
        const heroSub = document.querySelector(".hero-subtitle")?.textContent || "";
        const utter = new SpeechSynthesisUtterance(`${heroTitle}. ${heroSub}`);
        utter.onend = () => {
          readBtn.setAttribute("aria-pressed", "false");
          readBtn.textContent = "Read Aloud";
        };
        window.speechSynthesis.speak(utter);
        readBtn.setAttribute("aria-pressed", "true");
        readBtn.textContent = "Stop Audio";
      });
    }

    // Contact inquiry form
    document.getElementById("contact-inquiry-form")?.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = document.getElementById("contact-name").value.trim();
      const email = document.getElementById("contact-email").value.trim();
      const msg = document.getElementById("contact-message").value.trim();
      const statusEl = document.getElementById("contact-form-status");
      if (!name || !email || !email.includes("@") || !msg) {
        if (statusEl) statusEl.textContent = "Please enter your name, a valid email, and a message.";
        return;
      }
      if (statusEl) {
        statusEl.textContent = `Thank you, ${name}. Your educational inquiry has been recorded locally (demo mode).`;
      }
      e.target.reset();
      showToast("Inquiry validated and recorded.");
    });

    // Privacy modal
    const modal = document.getElementById("privacy-modal");
    document.getElementById("footer-privacy-btn")?.addEventListener("click", () => {
      if (modal) modal.hidden = false;
    });
    document.getElementById("close-privacy-modal")?.addEventListener("click", () => {
      if (modal) modal.hidden = true;
    });
    modal?.addEventListener("click", (e) => {
      if (e.target === modal) modal.hidden = true;
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && modal && !modal.hidden) modal.hidden = true;
    });

    if (window.lucide && typeof window.lucide.createIcons === "function") {
      window.lucide.createIcons();
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
