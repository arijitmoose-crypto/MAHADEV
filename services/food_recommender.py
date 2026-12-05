"""Lifestyle x Diet x Budget x Region Educational Meal Generator.

Guarantees:
- Adapts Breakfast, Lunch, Dinner, Snacks & Balanced Plate Explanation across all
  16 lifestyle groups, dietary traditions (including strict Jain), cooking time,
  cooking facilities, allergies, budget tier, and local region.
- Explains WHY every food card fits the user's specific circumstances.
- Labels all regional foods as "typical regional examples" unless verified via
  user selection or a future connected provider.
- Never generates therapeutic diets for diabetes, kidney disease, pregnancy
  complications, or allergies; directs users to qualified clinicians/RDs.
"""

from __future__ import annotations

from typing import Any, Protocol

from data.educational_content import HEALTH_NEED_GUIDES, LIFESTYLE_GROUPS
from data.regional_foods import REGIONAL_FOODS, STATE_TO_MACRO_REGION
from services.user_preferences import UserPreferences

LIFESTYLE_MEAL_RATIONALE: dict[str, dict[str, str]] = {
    "students": {
        "focus": "Quick-prep, affordable foods that support steady focus during classes and study.",
        "snack_note": "Portable, low-cost snacks help bridge long gaps between lectures.",
    },
    "office_workers": {
        "focus": "Balanced fiber + protein combinations that avoid heavy midday sluggishness at a desk.",
        "snack_note": "Light whole-food snacks reduce reliance on sugary tea-time biscuits.",
    },
    "farmers": {
        "focus": "Sustained-energy complex grains, hearty pulses, and cooling hydration for outdoor field hours.",
        "snack_note": "Quick mineral- and fluid-rich breaks replenish sweat during warm workdays.",
    },
    "manual_labourers": {
        "focus": "Budget-friendly, energy-sustaining staple grains paired with dals, groundnuts, or eggs/fish.",
        "snack_note": "Filling, easy-to-carry energy snacks support physically demanding shifts.",
    },
    "homemakers": {
        "focus": "Practical family-pot meals that nourish everyone without extra separate cooking stress.",
        "snack_note": "Remembering mid-day nourishment keeps energy steady across household care.",
    },
    "pregnant_people": {
        "focus": "Freshly cooked, food-safe home meals emphasizing folate-rich greens, iron pairings, calcium, and protein.",
        "snack_note": "Small, gentle snacks ease nausea or fullness—always follow your obstetrician's guidance.",
    },
    "breastfeeding_mothers": {
        "focus": "Warm, nourishing whole meals and steady hydration supporting postpartum comfort and lactation.",
        "snack_note": "Easy one-handed snacks (fruits, roasted chana, curd) help between feeds.",
    },
    "athletes": {
        "focus": "Carbohydrate-rich regional staples paired with reliable protein for training and recovery.",
        "snack_note": "Pre- and post-training whole-food snacks support muscle recovery without powder reliance.",
    },
    "gym_users": {
        "focus": "Whole-food protein variety (dals, sattu, curd/paneer, eggs, soy, fish) alongside balanced grains.",
        "snack_note": "Everyday kitchen proteins deliver amino acids plus fiber and micronutrients.",
    },
    "fitness_beginners": {
        "focus": "Approachable, familiar home foods that make healthy eating feel sustainable, not restrictive.",
        "snack_note": "Simple fruit or roasted pulse swaps build confidence step by step.",
    },
    "children": {
        "focus": "Colorful, familiar family meals supporting growth and active play—never adult dieting.",
        "snack_note": "Nourishing, age-safe textures (soft fruits, idli, khichdi, curd) support growing bodies.",
    },
    "teenagers": {
        "focus": "Growth-spurt friendly meals rich in calcium, iron pairings, and steady whole-grain energy.",
        "snack_note": "Filling study & sports snacks support busy school schedules without crash diets.",
    },
    "adults": {
        "focus": "Balanced ICMR-NIN/WHO style home plates combining grains/millets, pulses, vegetables, and hydration.",
        "snack_note": "Whole-food snacks steady appetite comfortably across work and family life.",
    },
    "elderly_people": {
        "focus": "Easy-to-chew, gentle-digestion meals prioritizing protein, calcium, fiber, and hydration.",
        "snack_note": "Soft, hydrating snacks (curd, soft fruits, warm porridge) support comfortable eating.",
    },
    "people_with_disabilities": {
        "focus": "Low-barrier, adaptable meal ideas matching available kitchen setup and prep energy.",
        "snack_note": "Minimal-prep nutritious items reduce kitchen fatigue while keeping variety high.",
    },
    "sedentary_lifestyles": {
        "focus": "Fiber-rich millets, gourds, greens, and balanced pulses that support comfortable digestion.",
        "snack_note": "Light, unsweetened hydration and whole fruits fit lower-exertion days.",
    },
}

CLINICAL_WARNING_MAP: dict[str, dict[str, str]] = {
    "diabetes_awareness": {
        "label": "Diabetes Education Boundary",
        "warning": (
            "This educational food guide does NOT create an individualized diabetic diet. "
            "Consult a Registered Dietitian (RD) and physician for carbohydrate targets and medication safety."
        ),
    },
    "kidney_awareness": {
        "label": "Kidney Care Boundary",
        "warning": (
            "Kidney disease requires strict individualized potassium, phosphorus, protein, sodium, "
            "and fluid management. Consult your nephrologist and Renal Dietitian before changing meals."
        ),
    },
    "pregnancy_complications": {
        "label": "Pregnancy Care Boundary",
        "warning": (
            "For pregnancy or pregnancy complications (e.g., gestational diabetes, anemia, blood pressure), "
            "follow your obstetrician, midwife, and prenatal Registered Dietitian."
        ),
    },
    "heart_bp_awareness": {
        "label": "Heart / Blood Pressure Boundary",
        "warning": (
            "Individualized sodium, fat, and cardiac nutrition targets should be coordinated with your "
            "physician or Registered Dietitian."
        ),
    },
    "anaemia_awareness": {
        "label": "Anaemia Care Boundary",
        "warning": (
            "Food education supports iron literacy, but clinical anaemia requires blood testing and "
            "clinician-prescribed therapy."
        ),
    },
    "bone_health": {
        "label": "Bone Health Note",
        "warning": (
            "Discuss vitamin D testing, calcium needs, or bone density care with your physician."
        ),
    },
    "disability_adapted": {
        "label": "Adapted Nutrition & Feeding Note",
        "warning": (
            "If chewing, swallowing, or mobility barriers affect meals, consult an occupational therapist, "
            "speech-language clinician, or Registered Dietitian."
        ),
    },
}


class FoodDataProvider(Protocol):
    @property
    def is_live_market_data(self) -> bool:
        ...

    def list_foods(self) -> list[dict[str, Any]]:
        ...


class StaticRegionalFoodProvider:
    @property
    def is_live_market_data(self) -> bool:
        return False

    def list_foods(self) -> list[dict[str, Any]]:
        return [dict(item) for item in REGIONAL_FOODS]


class LiveFoodDataProviderStub:
    """Extensible stub for future verified local food or live price APIs."""

    def __init__(self, endpoint: str = "") -> None:
        self.endpoint = endpoint

    @property
    def is_live_market_data(self) -> bool:
        return False

    def list_foods(self) -> list[dict[str, Any]]:
        raise NotImplementedError("No live external food provider is connected.")


class FoodRecommender:
    """Generates dynamic, explained educational meal guides for all 16 lifestyle groups."""

    def __init__(self, provider: FoodDataProvider | None = None) -> None:
        self.provider: FoodDataProvider = provider or StaticRegionalFoodProvider()

    def recommend(self, prefs: UserPreferences) -> dict[str, Any]:
        macro_region = STATE_TO_MACRO_REGION.get(prefs.location.state, "All India")
        allergy_set = {a.lower() for a in prefs.allergies}
        avoid_terms = [t.lower() for t in prefs.custom_avoidances if t.strip()]
        available_ids = set(prefs.available_food_ids)

        eligible: list[dict[str, Any]] = []
        for raw in self.provider.list_foods():
            if not self._matches_diet(raw, prefs.dietary_preference):
                continue
            if allergy_set & {a.lower() for a in raw.get("allergens", [])}:
                continue
            if self._matches_avoid_terms(raw, avoid_terms):
                continue
            if prefs.strict_available_only and raw["id"] not in available_ids:
                continue
            if not self._matches_cooking_constraints(raw, prefs):
                continue

            item = dict(raw)
            item["is_user_selected_available"] = raw["id"] in available_ids
            item["in_user_region"] = (
                macro_region in raw["macro_regions"] or "All India" in raw["macro_regions"]
            )
            item["data_status_label"] = (
                "Selected by you as available locally"
                if item["is_user_selected_available"]
                else "Typical regional example (verify local availability)"
            )
            item["score"] = self._score_item(item, prefs, macro_region)
            eligible.append(item)

        # Fallback if strict cooking/time filters leave too few items
        if len(eligible) < 4 and not prefs.strict_available_only:
            eligible = self._relaxed_eligible_pool(prefs, macro_region, allergy_set, avoid_terms, available_ids)

        # Add user-entered custom local foods into eligible pool
        for idx, custom_name in enumerate(prefs.custom_available_foods):
            eligible.append(
                {
                    "id": f"custom_food_{idx}",
                    "name": custom_name,
                    "local_names": "Your local item",
                    "macro_regions": [macro_region],
                    "season": [prefs.season],
                    "category": "custom",
                    "nutritional_role": "User-confirmed locally available staple",
                    "meal_slots": ["breakfast", "lunch", "dinner", "snack"],
                    "budget_tier": prefs.budget_tier,
                    "cooking_facilities": [prefs.cooking_facility],
                    "cooking_time": [prefs.cooking_time],
                    "preparation_ideas": "Combine with a grain/millet, pulse or protein, and seasonal vegetable.",
                    "cultural_notes": "Added directly from your local availability list.",
                    "is_user_selected_available": True,
                    "in_user_region": True,
                    "data_status_label": "Added by you as available near you",
                    "score": 120,
                }
            )

        eligible.sort(key=lambda x: x["score"], reverse=True)

        lifestyle_info = next(
            (g for g in LIFESTYLE_GROUPS if g["id"] == prefs.lifestyle_group),
            {"id": "adults", "label": "Adults", "focus": "Balanced everyday home meals"},
        )
        lifestyle_rationale = LIFESTYLE_MEAL_RATIONALE.get(
            prefs.lifestyle_group, LIFESTYLE_MEAL_RATIONALE["adults"]
        )

        meals = {
            "breakfast": self._build_meal_slot("breakfast", eligible, prefs, macro_region, lifestyle_rationale),
            "lunch": self._build_meal_slot("lunch", eligible, prefs, macro_region, lifestyle_rationale),
            "snack": self._build_meal_slot("snack", eligible, prefs, macro_region, lifestyle_rationale),
            "dinner": self._build_meal_slot("dinner", eligible, prefs, macro_region, lifestyle_rationale),
        }

        balanced_plate = self._build_balanced_plate_explanation(prefs, macro_region, lifestyle_info)
        clinical_warnings = self._build_clinical_warnings(prefs)

        return {
            "provenance": {
                "is_live_market_data": self.provider.is_live_market_data,
                "label": (
                    "Connected verified provider"
                    if self.provider.is_live_market_data
                    else "Typical regional examples (no live market prices or stock claimed)"
                ),
                "macro_region": macro_region,
                "region_display": self._format_region(prefs),
            },
            "profile_summary": {
                "lifestyle_group": lifestyle_info["label"],
                "lifestyle_focus": lifestyle_info["focus"],
                "dietary_preference": prefs.dietary_preference,
                "budget_tier": prefs.budget_tier,
                "cooking_facility": prefs.cooking_facility,
                "cooking_time": prefs.cooking_time,
                "age_group": prefs.age_group,
                "occupation": prefs.occupation,
            },
            "meals": meals,
            "balanced_plate_explanation": balanced_plate,
            "clinical_warnings": clinical_warnings,
        }

    def _build_meal_slot(
        self,
        slot: str,
        pool: list[dict[str, Any]],
        prefs: UserPreferences,
        macro_region: str,
        lifestyle_rationale: dict[str, str],
    ) -> dict[str, Any]:
        slot_candidates = [item for item in pool if slot in item.get("meal_slots", [])]
        if not slot_candidates:
            slot_candidates = pool[:3]

        primary = slot_candidates[0] if slot_candidates else None
        companion = next(
            (c for c in slot_candidates[1:] if primary and c["category"] != primary["category"]),
            slot_candidates[1] if len(slot_candidates) > 1 else None,
        )
        alternatives = [
            {
                "id": alt["id"],
                "name": alt["name"],
                "data_status_label": alt["data_status_label"],
                "preparation_ideas": alt["preparation_ideas"],
            }
            for alt in slot_candidates[1:5]
            if not primary or alt["id"] != primary["id"]
        ]

        if not primary:
            return {
                "slot": slot,
                "title": f"No exact {slot} match under strict availability filter",
                "items": [],
                "why_recommended": (
                    "You enabled 'Only use foods I selected' with fewer compatible items for this slot. "
                    "Select a few more foods available near you or disable the strict filter."
                ),
                "alternatives": [],
            }

        chosen_items = [primary] + ([companion] if companion else [])
        why_parts = [
            f"Tailored for {prefs.lifestyle_group.replace('_', ' ')} ({prefs.age_group} age group)",
            f"matching {macro_region} culinary patterns" if primary.get("in_user_region") else "using broad Indian pantry staples",
            f"and {prefs.dietary_preference.replace('_', '-')} preferences" if prefs.dietary_preference != "no_preference" else "",
            f"within {prefs.cooking_time.replace('_', ' ')} prep & {prefs.cooking_facility.replace('_', ' ')}.",
        ]
        if slot == "snack":
            why_parts.append(lifestyle_rationale["snack_note"])
        else:
            why_parts.append(lifestyle_rationale["focus"])

        if prefs.occupation:
            why_parts.append(f"Supports your daily routine as: {prefs.occupation}.")
        if primary.get("is_user_selected_available"):
            why_parts.append("Uses foods you confirmed are available near you.")

        return {
            "slot": slot,
            "title": " + ".join(i["name"] for i in chosen_items),
            "items": [
                {
                    "id": i["id"],
                    "name": i["name"],
                    "local_names": i.get("local_names", ""),
                    "category": i.get("category", "grains_millets"),
                    "approx_calories": i.get("approx_calories", 200),
                    "serving_label": i.get("serving_label", "1 serving"),
                    "nutritional_role": i.get("nutritional_role", ""),
                    "preparation_ideas": i.get("preparation_ideas", ""),
                    "data_status_label": i["data_status_label"],
                    "is_user_selected_available": i["is_user_selected_available"],
                }
                for i in chosen_items
            ],
            "why_recommended": " ".join(p for p in why_parts if p),
            "alternatives": alternatives,
        }

    def _relaxed_eligible_pool(
        self,
        prefs: UserPreferences,
        macro_region: str,
        allergy_set: set[str],
        avoid_terms: list[str],
        available_ids: set[str],
    ) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        for raw in self.provider.list_foods():
            if not self._matches_diet(raw, prefs.dietary_preference):
                continue
            if allergy_set & {a.lower() for a in raw.get("allergens", [])}:
                continue
            if self._matches_avoid_terms(raw, avoid_terms):
                continue
            item = dict(raw)
            item["is_user_selected_available"] = raw["id"] in available_ids
            item["in_user_region"] = (
                macro_region in raw["macro_regions"] or "All India" in raw["macro_regions"]
            )
            item["data_status_label"] = (
                "Selected by you as available locally"
                if item["is_user_selected_available"]
                else "Typical regional example (verify local availability)"
            )
            item["score"] = self._score_item(item, prefs, macro_region)
            results.append(item)
        return results

    @staticmethod
    def _matches_diet(item: dict[str, Any], diet: str) -> bool:
        if not diet or diet == "no_preference":
            return True
        return diet in item.get("diet_tags", [])

    @staticmethod
    def _matches_avoid_terms(item: dict[str, Any], avoid_terms: list[str]) -> bool:
        if not avoid_terms:
            return False
        haystack = " ".join(
            [item.get("name", ""), item.get("local_names", ""), item.get("preparation_ideas", "")]
        ).lower()
        return any(term in haystack for term in avoid_terms)

    @staticmethod
    def _matches_cooking_constraints(item: dict[str, Any], prefs: UserPreferences) -> bool:
        if prefs.cooking_facility == "minimal_nocook":
            if "minimal_nocook" not in item.get("cooking_facilities", []):
                return False
        if prefs.cooking_time == "under_15":
            if "under_15" not in item.get("cooking_time", []):
                return False
        if prefs.budget_tier == "budget_friendly" and item.get("budget_tier") == "flexible":
            return False
        return True

    @staticmethod
    def _score_item(item: dict[str, Any], prefs: UserPreferences, macro_region: str) -> int:
        score = 10
        if item.get("is_user_selected_available"):
            score += 60
        if macro_region in item.get("macro_regions", []):
            score += 30
        elif "All India" in item.get("macro_regions", []):
            score += 10
        if prefs.budget_tier == item.get("budget_tier"):
            score += 12
        if prefs.season != "all_season" and prefs.season in item.get("season", []):
            score += 8
        # Lifestyle-specific boost
        if prefs.lifestyle_group in {"athletes", "gym_users", "pregnant_people", "breastfeeding_mothers"}:
            if item.get("category") in {"pulses_proteins", "dairy_fermented"}:
                score += 10
        if prefs.lifestyle_group in {"farmers", "manual_labourers"}:
            if item.get("category") in {"grains_millets", "hydration_beverages"}:
                score += 10
        if prefs.lifestyle_group in {"students", "office_workers"}:
            if "under_15" in item.get("cooking_time", []):
                score += 8
        if prefs.lifestyle_group == "elderly_people":
            if item.get("id") in {"rasam_curd_rice", "thepla_khichdi_usal", "ragi_millets_south", "curd_chaas_dairy"}:
                score += 12
        return score

    @staticmethod
    def _build_balanced_plate_explanation(
        prefs: UserPreferences,
        macro_region: str,
        lifestyle_info: dict[str, str],
    ) -> dict[str, Any]:
        return {
            "heading": f"Balanced Regional Plate Concept ({macro_region})",
            "summary": (
                f"Inspired by ICMR-NIN and WHO general healthy-eating literacy for {lifestyle_info['label']}: "
                "combine familiar whole grains/millets (about 1/4 plate) with pulses/proteins (about 1/4 plate), "
                "plenty of seasonal vegetables & local fruits (~1/2 plate across the day), modest traditional oils/seeds, "
                "and plain safe drinking water—without calorie counting or supplement meal replacements."
            ),
            "why_this_plate": (
                f"Adapted for {prefs.dietary_preference.replace('_', ' ')} eating, "
                f"{prefs.budget_tier.replace('_', ' ')} pantry access, and {prefs.cooking_facility.replace('_', ' ')}."
            ),
        }

    @staticmethod
    def _build_clinical_warnings(prefs: UserPreferences) -> list[dict[str, str]]:
        warnings: list[dict[str, str]] = []
        active_contexts = set(prefs.health_contexts)
        if prefs.lifestyle_group == "pregnant_people":
            active_contexts.add("pregnancy_complications")
        if prefs.lifestyle_group == "people_with_disabilities":
            active_contexts.add("disability_adapted")

        for ctx in sorted(active_contexts):
            if ctx in CLINICAL_WARNING_MAP:
                warnings.append(CLINICAL_WARNING_MAP[ctx])

        if prefs.allergies or prefs.custom_avoidances:
            warnings.append(
                {
                    "label": "Food Allergy & Intolerance Safety",
                    "warning": (
                        "Allergens you selected were filtered from these educational examples, but shared kitchens "
                        "and packaged foods still carry cross-contact risk. Consult an allergist or RD for clinical allergy plans."
                    ),
                }
            )
        return warnings

    @staticmethod
    def _format_region(prefs: UserPreferences) -> str:
        parts = [
            p
            for p in (
                prefs.location.city_village,
                prefs.location.district,
                prefs.location.state,
                prefs.location.country,
            )
            if p
        ]
        return ", ".join(parts) if parts else "General / Region Skipped"
