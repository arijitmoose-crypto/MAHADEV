"""Location mapping, Local Food Explorer, availability filter, and Smart Food Substitutions.

Never fabricates market prices or real-time store inventory.
Explicitly labels curated entries as "typical_regional_example" unless marked
available by the user or supplied by a future verified provider.
"""

from __future__ import annotations

import math
from typing import Any, Protocol

from data.regional_foods import (
    LOCATION_HIERARCHY,
    REGIONAL_FOODS,
    REGION_BOUNDING_BOXES,
    SMART_SUBSTITUTIONS,
    STATE_TO_MACRO_REGION,
)
from services.user_preferences import UserPreferences


class LocationProvider(Protocol):
    """Extensible interface for future verified geocoding or local-market APIs."""

    def get_hierarchy(self) -> dict[str, Any]:
        ...

    def resolve_coordinates(self, latitude: float, longitude: float) -> dict[str, Any]:
        ...


class LocationService:
    """Region mapping, local food exploration, and smart substitution engine."""

    def __init__(
        self,
        hierarchy: dict[str, dict[str, dict[str, list[str]]]] | None = None,
        bounding_boxes: list[dict[str, Any]] | None = None,
    ) -> None:
        self._hierarchy = hierarchy or LOCATION_HIERARCHY
        self._bounding_boxes = bounding_boxes or REGION_BOUNDING_BOXES

    def get_hierarchy(self) -> dict[str, Any]:
        return {
            "hierarchy": self._hierarchy,
            "state_to_macro_region": STATE_TO_MACRO_REGION,
            "supports_manual_custom_city": True,
            "external_geocoding_enabled": False,
        }

    @staticmethod
    def resolve_macro_region(state: str, country: str = "") -> str:
        if state and state in STATE_TO_MACRO_REGION:
            return STATE_TO_MACRO_REGION[state]
        if country and country != "India":
            return "All India"
        return "All India"

    def resolve_coordinates(self, latitude: float, longitude: float) -> dict[str, Any]:
        """Resolve explicit browser coordinates offline with graceful manual fallback."""
        if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
            return self._fallback_response(
                "Coordinates were out of range. Switched gracefully to manual selection."
            )

        candidates: list[tuple[float, dict[str, Any]]] = []
        for box in self._bounding_boxes:
            lat_min, lat_max = box["lat_range"]
            lon_min, lon_max = box["lon_range"]
            if lat_min <= latitude <= lat_max and lon_min <= longitude <= lon_max:
                c_lat, c_lon = box["center"]
                dist = math.hypot(latitude - c_lat, longitude - c_lon)
                candidates.append((dist, box))

        if candidates:
            candidates.sort(key=lambda pair: pair[0])
            best = candidates[0][1]
            macro = self.resolve_macro_region(best["state"], best["country"])
            return {
                "resolved": True,
                "fallback_used": False,
                "approximate": True,
                "macro_region": macro,
                "location": {
                    "country": best["country"],
                    "state": best["state"],
                    "district": best["district"],
                    "city_village": best["city_village"],
                    "detection_method": "browser_geolocation",
                },
                "message": (
                    f"Matched approximate region: {best['state']} ({macro}). "
                    "Edit district or city/village anytime."
                ),
            }

        return self._fallback_response(
            "Approximate coordinates sit outside mapped regional boxes. Switched gracefully "
            "to manual selection—you can select or type any city/village."
        )

    @staticmethod
    def _fallback_response(message: str) -> dict[str, Any]:
        return {
            "resolved": False,
            "fallback_used": True,
            "approximate": True,
            "macro_region": "All India",
            "location": {
                "country": "Global / General",
                "state": "General Balanced Pantry",
                "district": "Any District",
                "city_village": "",
                "detection_method": "manual",
            },
            "message": message,
        }

    def explore_local_foods(self, prefs: UserPreferences) -> dict[str, Any]:
        """Explore regional & seasonal foods, availability mode, and smart substitutions."""
        macro_region = self.resolve_macro_region(prefs.location.state, prefs.location.country)
        available_ids = set(prefs.available_food_ids)
        allergy_set = {a.lower() for a in prefs.allergies}

        regional_items: list[dict[str, Any]] = []
        user_available_items: list[dict[str, Any]] = []

        for raw in REGIONAL_FOODS:
            if prefs.dietary_preference != "no_preference" and prefs.dietary_preference not in raw["diet_tags"]:
                continue
            if allergy_set & {a.lower() for a in raw.get("allergens", [])}:
                continue

            is_user_available = raw["id"] in available_ids
            in_macro = macro_region in raw["macro_regions"] or "All India" in raw["macro_regions"]
            in_season = prefs.season == "all_season" or prefs.season in raw.get("season", []) or "all_season" in raw.get("season", [])

            if prefs.strict_available_only and not is_user_available:
                continue

            item = dict(raw)
            item["is_user_selected_available"] = is_user_available
            item["in_user_macro_region"] = in_macro
            item["in_selected_season"] = in_season
            item["provenance_label"] = (
                "Selected by you as available locally"
                if is_user_available
                else "Typical regional example (verify local market availability)"
            )
            item["why_in_explorer"] = self._explain_explorer_item(
                item, macro_region, prefs.budget_tier, is_user_available
            )

            if is_user_available:
                user_available_items.append(item)
            else:
                regional_items.append(item)

        # Add user-entered custom local foods
        for idx, custom_name in enumerate(prefs.custom_available_foods):
            user_available_items.append(
                {
                    "id": f"custom_local_{idx}",
                    "name": custom_name,
                    "local_names": "Added by you",
                    "category": "custom",
                    "approx_calories": 200,
                    "serving_label": "1 serving",
                    "macro_regions": [macro_region],
                    "season": [prefs.season],
                    "nutritional_role": "User-identified local food item",
                    "budget_tier": prefs.budget_tier,
                    "preparation_ideas": "Pair with a familiar grain/millet, pulse or protein, and vegetables.",
                    "is_user_selected_available": True,
                    "in_user_macro_region": True,
                    "in_selected_season": True,
                    "provenance_label": "Added by you as available near you",
                    "why_in_explorer": "Included because you specifically listed it as obtainable in your area.",
                }
            )

        regional_items.sort(
            key=lambda x: (
                not x["in_user_macro_region"],
                not x["in_selected_season"],
                x["budget_tier"] != "budget_friendly",
                x["name"],
            )
        )

        substitutions = self.get_smart_substitutions(prefs.allergies, macro_region)

        return {
            "macro_region": macro_region,
            "strict_available_only": prefs.strict_available_only,
            "market_guidance": (
                "No live market prices or store stock are invented here. Look for fresh seasonal "
                "produce, dry whole pulses, and local millets in neighborhood markets or kitchen "
                "gardens, and use the checkboxes to mark foods available near you."
            ),
            "user_available_foods": user_available_items,
            "typical_regional_examples": regional_items,
            "smart_substitutions": substitutions,
        }

    @staticmethod
    def _explain_explorer_item(
        item: dict[str, Any],
        macro_region: str,
        budget_tier: str,
        is_user_available: bool,
    ) -> str:
        parts: list[str] = []
        if is_user_available:
            parts.append("Prioritized because you marked it available near you.")
        elif macro_region in item["macro_regions"]:
            parts.append(f"Typical staple example in {macro_region}.")
        else:
            parts.append("Broadly familiar Indian household reference.")

        if item.get("budget_tier") == "budget_friendly" and budget_tier == "budget_friendly":
            parts.append("Fits a budget-friendly pantry without costly specialty items.")
        parts.append(f"Role: {item.get('nutritional_role', 'Balanced everyday nutrition')}.")
        return " ".join(parts)

    @staticmethod
    def get_smart_substitutions(allergies: list[str], macro_region: str = "All India") -> list[dict[str, Any]]:
        allergy_set = {a.lower() for a in allergies}
        results: list[dict[str, Any]] = []
        for sub in SMART_SUBSTITUTIONS:
            excluded = {a.lower() for a in sub.get("excluded_if_allergies", [])}
            if allergy_set & excluded:
                continue
            item = dict(sub)
            item["why_helpful"] = (
                f"Offers an accessible everyday swap in {macro_region} while clearly noting "
                "nutritional differences rather than claiming an identical replacement."
            )
            results.append(item)
        return results
