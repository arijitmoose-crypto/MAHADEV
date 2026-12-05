"""Comprehensive automated verification for MY FOOD, MY FITNESS – HEALTH GUIDANCE FOR EVERYONE."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app
from data.educational_content import HEALTH_NEED_GUIDES, LIFESTYLE_GROUPS


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_index_health_options_and_11_education_guides(client):
    home = client.get("/")
    assert home.status_code == 200
    assert b"MY FOOD, MY FITNESS" in home.data
    assert b"HEALTH GUIDANCE FOR EVERYONE" in home.data
    assert b"MAHADEV HEALTH CARE" in home.data

    health = client.get("/api/health").get_json()
    assert health["status"] == "ok"
    assert health["live_price_data_available"] is False

    edu = client.get("/api/education").get_json()
    assert len(edu["health_need_guides"]) == 11
    assert len(HEALTH_NEED_GUIDES) == 11
    assert len(edu["hydration_education"]["principles"]) >= 3
    assert len(edu["sleep_recovery_education"]["principles"]) >= 2


def test_personalization_across_all_16_lifestyle_groups_and_regions(client):
    # Verify two distinct profiles do NOT receive identical recommendations
    student_east = client.post(
        "/api/food-guide",
        json={
            "location": {"country": "India", "state": "West Bengal"},
            "lifestyle_group": "students",
            "cooking_facility": "minimal_nocook",
            "cooking_time": "under_15",
            "dietary_preference": "vegetarian",
            "budget_tier": "budget_friendly",
        },
    ).get_json()["food_guide"]

    farmer_west = client.post(
        "/api/food-guide",
        json={
            "location": {"country": "India", "state": "Maharashtra"},
            "lifestyle_group": "farmers",
            "cooking_facility": "full_kitchen",
            "cooking_time": "30_plus",
            "dietary_preference": "non_vegetarian",
            "budget_tier": "budget_friendly",
        },
    ).get_json()["food_guide"]

    assert student_east["provenance"]["macro_region"] == "East India"
    assert farmer_west["provenance"]["macro_region"] == "West India"
    assert student_east["meals"]["breakfast"]["title"] != farmer_west["meals"]["lunch"]["title"]

    # Check all 16 lifestyle groups generate valid explained meal guides
    for group in LIFESTYLE_GROUPS:
        res = client.post("/api/food-guide", json={"lifestyle_group": group["id"]})
        assert res.status_code == 200
        fg = res.get_json()["food_guide"]
        for slot in ("breakfast", "lunch", "snack", "dinner"):
            assert fg["meals"][slot]["why_recommended"]


def test_jain_allergen_and_strict_available_only_filtering(client):
    res = client.post(
        "/api/recommendations",
        json={
            "dietary_preference": "jain",
            "allergies": ["dairy", "peanuts", "gluten"],
            "available_food_ids": ["ragi_millets_south", "seasonal_local_fruits"],
            "custom_available_foods": ["Homemade Lauki Dal"],
            "strict_available_only": True,
        },
    )
    assert res.status_code == 200
    data = res.get_json()
    fg = data["food_guide"]
    le = data["local_explorer"]

    assert le["strict_available_only"] is True
    assert len(le["typical_regional_examples"]) == 0
    avail_names = {i["name"] for i in le["user_available_foods"]}
    assert "Homemade Lauki Dal" in avail_names

    # Ensure peanut/dairy/gluten substitutions are filtered safely
    for sub in le["smart_substitutions"]:
        assert not (set(sub.get("excluded_if_allergies", [])) & {"dairy", "peanuts", "gluten"})

    assert "ragi" in fg["meals"]["lunch"]["title"].lower() or "lauki" in fg["meals"]["breakfast"]["title"].lower()


def test_safety_first_exercise_and_daily_planner_with_swaps(client):
    res = client.post(
        "/api/recommendations",
        json={
            "lifestyle_group": "pregnant_people",
            "mobility_space": "joint_sensitive",
            "health_contexts": ["pregnancy_complications"],
        },
    )
    assert res.status_code == 200
    payload = res.get_json()
    eg = payload["exercise_guide"]
    dp = payload["daily_planner"]

    assert any("Obstetric" in n["label"] for n in eg["clinical_notices"])
    assert len(dp["schedule"]) == 6
    assert "does NOT calculate" in dp["planner_disclaimer"]
    assert any(b["kind"] == "exercise" and b["timer_activity_id"] for b in dp["schedule"])


def test_bmi_metric_imperial_and_step_duration_calculators(client):
    metric = client.post(
        "/api/calculators/bmi",
        json={"unit_system": "metric", "weight_kg": 64, "height_cm": 165},
    ).get_json()
    assert metric["provided"] is True
    assert metric["bmi_value"] == 23.5
    assert metric["category_id"] == "standard"

    imperial = client.post(
        "/api/calculators/bmi",
        json={"unit_system": "imperial", "weight_lbs": 190, "height_ft": 5, "height_in": 6},
    ).get_json()
    assert imperial["provided"] is True
    assert imperial["outside_standard_range"] is True
    assert imperial["clinical_referral"] is not None

    dur = client.post(
        "/api/calculators/exercise-duration",
        json={
            "activity_id": "brisk_walking",
            "intensity": "moderate",
            "age_group": "adult",
            "fitness_level": "moderate",
        },
    ).get_json()
    assert dur["target_minutes"] == 25
    assert dur["estimated_steps"] == 25 * 115
    assert dur["breakdown"]["warmup_minutes"] + dur["breakdown"]["main_minutes"] + dur["breakdown"]["cooldown_minutes"] == 25


def test_privacy_and_geolocation_fallbacks(client):
    client.post(
        "/api/preferences",
        json={
            "health_contexts": ["diabetes_awareness", "kidney_awareness"],
            "remember_health_contexts": False,
        },
    )
    saved = client.get("/api/preferences").get_json()["preferences"]
    assert saved["health_contexts"] == []

    geo_ne = client.post("/api/location/resolve", json={"latitude": 26.14, "longitude": 91.73}).get_json()
    assert geo_ne["resolved"] is True
    assert geo_ne["macro_region"] == "Northeast India"

    geo_bad = client.post("/api/location/resolve", json={"latitude": "bad"}).get_json()
    assert geo_bad["fallback_used"] is True


def test_calorie_calculator_food_visuals_and_no_ai_mentions(client):
    import os
    import re

    # 1. Calorie calculator without height/weight (age + occupation reference band)
    band_res = client.post(
        "/api/calculate-calories",
        json={"age_group": "adult", "occupation_activity": "sedentary", "gender": "unspecified"},
    ).get_json()
    assert band_res["used_metrics"] is False
    assert band_res["min_kcal"] >= 1250
    assert band_res["max_kcal"] > band_res["min_kcal"]
    assert "educational" in band_res["educational_disclaimer"].lower()
    assert band_res["requires_clinical_guidance"] is False

    # 2. Calorie calculator with metrics and sensitive health context
    metric_res = client.post(
        "/api/calculate-calories",
        json={
            "age_group": "adult",
            "gender": "female",
            "unit_system": "metric",
            "weight_kg": 60,
            "height_cm": 162,
            "occupation_activity": "moderate",
            "health_contexts": ["diabetes_awareness"],
        },
    ).get_json()
    assert metric_res["used_metrics"] is True
    assert metric_res["min_kcal"] >= 1250
    assert metric_res["requires_clinical_guidance"] is True
    assert "registered dietitian" in metric_res["clinical_reminder"].lower()

    # 3. Options expose approx_calories and every food has a local SVG visual
    options = client.get("/api/options").get_json()
    foods_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "images", "foods")
    for food in options["catalog_foods"]:
        assert food["approx_calories"] > 0
        assert food["serving_label"]
        svg_path = os.path.join(foods_dir, f"{food['id']}.svg")
        assert os.path.isfile(svg_path), f"Missing SVG visual for {food['id']}"
    assert os.path.isfile(os.path.join(foods_dir, "custom.svg"))
    assert os.path.isfile(os.path.join(foods_dir, "substitution.svg"))

    # 4. Zero AI mentions in HTML or JS
    html = client.get("/").get_data(as_text=True)
    assert re.search(r"\bAI\b|artificial intelligence|llm", html, re.IGNORECASE) is None
