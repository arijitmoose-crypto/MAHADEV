"""Optional user profile normalization, validation, and privacy-safe persistence.

All personal fields are optional and skippable. Sensitive health details are
not saved to server session unless the user explicitly opts in.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

VALID_AGE_GROUPS = {"unspecified", "child", "teenager", "adult", "older_adult"}

VALID_LIFESTYLE_GROUPS = {
    "students",
    "office_workers",
    "farmers",
    "manual_labourers",
    "homemakers",
    "pregnant_people",
    "breastfeeding_mothers",
    "athletes",
    "gym_users",
    "fitness_beginners",
    "children",
    "teenagers",
    "adults",
    "elderly_people",
    "people_with_disabilities",
    "sedentary_lifestyles",
}

VALID_ACTIVITY_LEVELS = {"sedentary", "light", "moderate", "heavy_active"}
VALID_MOBILITY_SPACE = {"full_mobility", "small_home_space", "joint_sensitive", "seated_adapted"}

VALID_DIETARY_PREFERENCES = {
    "no_preference",
    "vegetarian",
    "vegan",
    "eggetarian",
    "non_vegetarian",
    "jain",
}

VALID_ALLERGENS = {
    "dairy",
    "gluten",
    "peanuts",
    "tree_nuts",
    "soy",
    "sesame",
    "mustard",
    "eggs",
    "fish",
    "shellfish",
}

VALID_BUDGET_TIERS = {"budget_friendly", "moderate", "flexible"}
VALID_COOKING_FACILITIES = {"full_kitchen", "basic_stove", "minimal_nocook"}
VALID_COOKING_TIMES = {"under_15", "15_to_30", "30_plus"}
VALID_EQUIPMENT = {"no_equipment", "basic_home", "bands_dumbbells", "gym_access", "adaptive_seated"}
VALID_EXERCISE_TIMES = {"10_min", "20_min", "30_plus_min"}

VALID_HEALTH_CONTEXTS = {
    "diabetes_awareness",
    "kidney_awareness",
    "pregnancy_complications",
    "anaemia_awareness",
    "heart_bp_awareness",
    "bone_health",
    "disability_adapted",
}


def _clean_text(value: Any, max_len: int = 80) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(value.strip().split())[:max_len]


def _clean_list(values: Any, allowed: set[str] | None = None, max_items: int = 40) -> list[str]:
    if not isinstance(values, list):
        return []
    cleaned: list[str] = []
    seen: set[str] = set()
    for item in values[:max_items]:
        text = _clean_text(item, max_len=80)
        if not text:
            continue
        if allowed is not None and text not in allowed:
            continue
        key = text.lower()
        if key not in seen:
            seen.add(key)
            cleaned.append(text)
    return cleaned


@dataclass
class LocationPreference:
    country: str = ""
    state: str = ""
    district: str = ""
    city_village: str = ""
    detection_method: str = "skipped"

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass
class UserPreferences:
    """Normalized optional profile supporting every personalization axis."""

    display_name: str = ""
    skipped_profile: bool = False
    remember_health_contexts: bool = False
    location: LocationPreference = field(default_factory=LocationPreference)
    age_group: str = "adult"
    lifestyle_group: str = "adults"
    occupation: str = ""
    activity_level: str = "light"
    mobility_space: str = "full_mobility"
    dietary_preference: str = "no_preference"
    cultural_notes: str = ""
    allergies: list[str] = field(default_factory=list)
    custom_avoidances: list[str] = field(default_factory=list)
    budget_tier: str = "budget_friendly"
    available_food_ids: list[str] = field(default_factory=list)
    custom_available_foods: list[str] = field(default_factory=list)
    strict_available_only: bool = False
    cooking_facility: str = "full_kitchen"
    cooking_time: str = "15_to_30"
    preferred_activities: list[str] = field(default_factory=list)
    equipment: str = "no_equipment"
    exercise_time: str = "20_min"
    health_contexts: list[str] = field(default_factory=list)
    season: str = "all_season"

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["location"] = self.location.to_dict()
        return payload

    def to_session_safe_dict(self) -> dict[str, Any]:
        """Keep session storage minimal; omit sensitive health contexts unless opted in."""
        payload = self.to_dict()
        if not self.remember_health_contexts:
            payload["health_contexts"] = []
            payload["cultural_notes"] = ""
        return payload


def normalize_preferences(raw: dict[str, Any] | None) -> UserPreferences:
    """Sanitize and normalize partial or complete optional user profile payloads."""
    if not isinstance(raw, dict):
        return UserPreferences()

    raw_loc = raw.get("location") if isinstance(raw.get("location"), dict) else {}
    detection_method = _clean_text(raw_loc.get("detection_method", "skipped"), 32)
    if detection_method not in {"skipped", "manual", "browser_geolocation"}:
        detection_method = "manual" if any(
            _clean_text(raw_loc.get(k, "")) for k in ("country", "state", "district", "city_village")
        ) else "skipped"

    location = LocationPreference(
        country=_clean_text(raw_loc.get("country", ""), 60),
        state=_clean_text(raw_loc.get("state", ""), 60),
        district=_clean_text(raw_loc.get("district", ""), 60),
        city_village=_clean_text(raw_loc.get("city_village", ""), 80),
        detection_method=detection_method,
    )

    age_group = _clean_text(raw.get("age_group", "adult"), 24)
    if age_group not in VALID_AGE_GROUPS:
        age_group = "adult"

    lifestyle = _clean_text(raw.get("lifestyle_group", "adults"), 40)
    if lifestyle not in VALID_LIFESTYLE_GROUPS:
        lifestyle = "adults"

    activity_level = _clean_text(raw.get("activity_level", "light"), 24)
    if activity_level not in VALID_ACTIVITY_LEVELS:
        activity_level = "light"

    mobility_space = _clean_text(raw.get("mobility_space", "full_mobility"), 32)
    if mobility_space not in VALID_MOBILITY_SPACE:
        mobility_space = "full_mobility"

    dietary = _clean_text(raw.get("dietary_preference", "no_preference"), 32)
    if dietary not in VALID_DIETARY_PREFERENCES:
        dietary = "no_preference"

    budget = _clean_text(raw.get("budget_tier", "budget_friendly"), 24)
    if budget not in VALID_BUDGET_TIERS:
        budget = "budget_friendly"

    facility = _clean_text(raw.get("cooking_facility", "full_kitchen"), 24)
    if facility not in VALID_COOKING_FACILITIES:
        facility = "full_kitchen"

    cook_time = _clean_text(raw.get("cooking_time", "15_to_30"), 24)
    if cook_time not in VALID_COOKING_TIMES:
        cook_time = "15_to_30"

    equipment = _clean_text(raw.get("equipment", "no_equipment"), 24)
    if equipment not in VALID_EQUIPMENT:
        equipment = "no_equipment"

    ex_time = _clean_text(raw.get("exercise_time", "20_min"), 24)
    if ex_time not in VALID_EXERCISE_TIMES:
        ex_time = "20_min"

    season = _clean_text(raw.get("season", "all_season"), 20)
    if season not in {"all_season", "summer", "monsoon", "winter"}:
        season = "all_season"

    return UserPreferences(
        display_name=_clean_text(raw.get("display_name", ""), 60),
        skipped_profile=bool(raw.get("skipped_profile", False)),
        remember_health_contexts=bool(raw.get("remember_health_contexts", False)),
        location=location,
        age_group=age_group,
        lifestyle_group=lifestyle,
        occupation=_clean_text(raw.get("occupation", ""), 60),
        activity_level=activity_level,
        mobility_space=mobility_space,
        dietary_preference=dietary,
        cultural_notes=_clean_text(raw.get("cultural_notes", ""), 120),
        allergies=_clean_list(raw.get("allergies", []), allowed=VALID_ALLERGENS, max_items=15),
        custom_avoidances=_clean_list(raw.get("custom_avoidances", []), allowed=None, max_items=20),
        budget_tier=budget,
        available_food_ids=_clean_list(raw.get("available_food_ids", []), allowed=None, max_items=50),
        custom_available_foods=_clean_list(raw.get("custom_available_foods", []), allowed=None, max_items=30),
        strict_available_only=bool(raw.get("strict_available_only", False)),
        cooking_facility=facility,
        cooking_time=cook_time,
        preferred_activities=_clean_list(raw.get("preferred_activities", []), allowed=None, max_items=15),
        equipment=equipment,
        exercise_time=ex_time,
        health_contexts=_clean_list(raw.get("health_contexts", []), allowed=VALID_HEALTH_CONTEXTS, max_items=10),
        season=season,
    )
