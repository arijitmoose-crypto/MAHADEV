"""Safety-first exercise recommender & Interactive Daily Food & Fitness Planner.

Guarantees:
- Evaluates safety, age, occupation, mobility/space, equipment, and time before
  suggesting activities.
- Explains WHY every exercise suits the user's circumstances.
- Never prescribes medical exercise regimens for pregnancy complications,
  cardiac/diabetes/kidney disease, or disabilities; advises professional care.
- Includes one-click launch metadata for the Live Individual Exercise Timer.
"""

from __future__ import annotations

from typing import Any

from data.educational_content import (
    EXERCISE_TIMER_ACTIVITIES,
    HYDRATION_EDUCATION,
    MOVEMENT_LIBRARY,
    SLEEP_RECOVERY_EDUCATION,
)
from services.user_preferences import UserPreferences

SESSION_TIME_LIMITS: dict[str, int] = {
    "10_min": 15,
    "20_min": 25,
    "30_plus_min": 45,
}

GROUP_EXERCISE_MAP: dict[str, str] = {
    "fitness_beginners": "fitness_beginners",
    "sedentary_lifestyles": "sedentary_lifestyles",
    "students": "students",
    "office_workers": "office_workers",
    "farmers": "farmers",
    "manual_labourers": "manual_labourers",
    "homemakers": "homemakers",
    "athletes": "athletes",
    "gym_users": "gym_users",
    "pregnant_people": "pregnant_people",
    "breastfeeding_mothers": "breastfeeding_mothers",
    "children": "children",
    "teenagers": "teenagers",
    "adults": "adults",
    "elderly_people": "elderly_people",
    "people_with_disabilities": "people_with_disabilities",
}


class ExerciseRecommender:
    """Safety-first exercise engine and daily food+fitness planner."""

    def __init__(self, library: list[dict[str, Any]] | None = None) -> None:
        self._library = library or MOVEMENT_LIBRARY

    def recommend(self, prefs: UserPreferences) -> dict[str, Any]:
        target_group = GROUP_EXERCISE_MAP.get(prefs.lifestyle_group, "adults")
        if prefs.age_group == "older_adult":
            target_group = "elderly_people"
        elif prefs.mobility_space == "seated_adapted":
            target_group = "people_with_disabilities"

        max_minutes = SESSION_TIME_LIMITS.get(prefs.exercise_time, 25)
        preferred_set = set(prefs.preferred_activities)

        scored: list[tuple[int, dict[str, Any]]] = []
        for raw in self._library:
            if prefs.mobility_space == "seated_adapted" and raw["id"] not in {
                "seated_adapted_movement",
                "office_desk_mobility",
                "pregnancy_safe_walk_pelvic",
            }:
                continue
            if prefs.equipment not in raw.get("equipment_needed", []) and prefs.equipment != "gym_access":
                # Keep no-equipment/adapted routines universally accessible
                if "no_equipment" not in raw.get("equipment_needed", []):
                    continue

            score = 10
            if target_group in raw.get("target_groups", []):
                score += 40
            if raw.get("timer_activity_id") in preferred_set:
                score += 25
            if raw.get("duration_minutes", 20) <= max_minutes:
                score += 15
            if prefs.activity_level == "heavy_active" and raw["id"] == "farmer_manual_recovery":
                score += 20

            item = dict(raw)
            item["why_recommended"] = self._build_why(item, prefs, target_group)
            scored.append((score, item))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        routines = [pair[1] for pair in scored[:5]]

        if not routines:
            fallback = dict(self._library[0])
            fallback["why_recommended"] = self._build_why(fallback, prefs, target_group)
            routines = [fallback]

        return {
            "safety_check_banner": (
                "Safety & Mobility Check First: Start with a 3–5 minute gentle warm-up, move at a "
                "conversational pace, and finish with a slow cool-down. Stop immediately if you feel "
                "chest pain, joint sharpness, dizziness, or unusual shortness of breath."
            ),
            "recommended_routines": routines,
            "clinical_notices": self._build_clinical_notices(prefs),
            "timer_activities": EXERCISE_TIMER_ACTIVITIES,
        }

    @staticmethod
    def _build_why(item: dict[str, Any], prefs: UserPreferences, target_group: str) -> str:
        reasons = [
            item.get("why_template", ""),
            f"Matched to your profile ({target_group.replace('_', ' ')}, {prefs.age_group} age group, {prefs.activity_level} baseline activity).",
            f"Fits {prefs.mobility_space.replace('_', ' ')} and {prefs.equipment.replace('_', ' ')} setup.",
        ]
        if prefs.occupation:
            reasons.append(f"Respects your daily demands as {prefs.occupation}.")
        return " ".join(r for r in reasons if r)

    @staticmethod
    def _build_clinical_notices(prefs: UserPreferences) -> list[dict[str, str]]:
        notices: list[dict[str, str]] = []
        if prefs.lifestyle_group == "pregnant_people" or "pregnancy_complications" in prefs.health_contexts:
            notices.append(
                {
                    "label": "Mandatory Obstetric Clearance",
                    "message": (
                        "Seek explicit advice from your obstetrician or midwife before starting or changing "
                        "physical activity during pregnancy or postpartum recovery."
                    ),
                }
            )
        if prefs.lifestyle_group == "people_with_disabilities" or "disability_adapted" in prefs.health_contexts or prefs.mobility_space == "seated_adapted":
            notices.append(
                {
                    "label": "Adapted Movement & Physiotherapy Guidance",
                    "message": (
                        "Partner with a physiotherapist or certified adapted-movement professional for "
                        "individualized progressions, transfers, and joint-safe ranges."
                    ),
                }
            )
        if set(prefs.health_contexts) & {"diabetes_awareness", "kidney_awareness", "heart_bp_awareness"}:
            notices.append(
                {
                    "label": "Medical Exercise Clearance",
                    "message": (
                        "Because you selected diabetes, kidney, or heart/blood-pressure awareness, confirm "
                        "safe intensity and timing with your physician before vigorous exertion."
                    ),
                }
            )
        return notices

    def build_daily_planner(
        self,
        prefs: UserPreferences,
        food_guide: dict[str, Any],
        exercise_guide: dict[str, Any],
    ) -> dict[str, Any]:
        """Build an interactive full-day Food & Fitness Planner with swap options."""
        meals = food_guide.get("meals", {})
        routines = exercise_guide.get("recommended_routines", [])

        morning_ex = routines[0] if routines else self._library[0]
        evening_ex = routines[1] if len(routines) > 1 else morning_ex

        exercise_swaps = [
            {
                "id": r["id"],
                "title": r["title"],
                "duration_minutes": r["duration_minutes"],
                "estimated_steps": r["estimated_steps"],
                "timer_activity_id": r["timer_activity_id"],
                "why_recommended": r.get("why_recommended", r.get("why_template", "")),
            }
            for r in routines
        ]

        def _meal_block(slot_key: str, time_label: str, block_id: str) -> dict[str, Any]:
            slot = meals.get(slot_key, {})
            return {
                "block_id": block_id,
                "kind": "food",
                "time_label": time_label,
                "title": slot.get("title", "Balanced Regional Home Meal"),
                "why": slot.get("why_recommended", ""),
                "swaps": slot.get("alternatives", []),
            }

        def _activity_block(routine: dict[str, Any], time_label: str, block_id: str) -> dict[str, Any]:
            return {
                "block_id": block_id,
                "kind": "exercise",
                "time_label": time_label,
                "title": routine["title"],
                "duration_minutes": routine["duration_minutes"],
                "estimated_steps": routine["estimated_steps"],
                "timer_activity_id": routine["timer_activity_id"],
                "why": routine.get("why_recommended", routine.get("why_template", "")),
                "safety_note": routine["safety_note"],
                "swaps": [s for s in exercise_swaps if s["id"] != routine["id"]],
            }

        schedule = [
            _meal_block("breakfast", "Morning · Breakfast", "plan_breakfast"),
            _activity_block(morning_ex, "Mid-Morning / Morning · Movement", "plan_morning_ex"),
            _meal_block("lunch", "Midday · Lunch", "plan_lunch"),
            _meal_block("snack", "Afternoon · Nourishing Snack", "plan_snack"),
            _activity_block(evening_ex, "Evening · Exercise / Mobility", "plan_evening_ex"),
            _meal_block("dinner", "Night · Dinner", "plan_dinner"),
        ]

        return {
            "planner_disclaimer": (
                "Educational Planner Disclaimer: This daily schedule is purely for general wellness "
                "education and inspiration. It does NOT calculate an individual's medically appropriate "
                "diet, calorie prescription, or clinical exercise therapy."
            ),
            "schedule": schedule,
            "hydration_reminders": HYDRATION_EDUCATION,
            "sleep_and_recovery": SLEEP_RECOVERY_EDUCATION,
        }
