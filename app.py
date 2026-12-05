"""Flask application entrypoint for MY FOOD, MY FITNESS – HEALTH GUIDANCE FOR EVERYONE."""

from __future__ import annotations

from typing import Any

from flask import Flask, jsonify, render_template, request, session

from config import AppConfig
from data.educational_content import (
    ALLERGEN_DEFINITIONS,
    CULTURAL_RESPECT_CHARTER,
    DIETARY_TRADITIONS,
    EDUCATIONAL_VS_CLINICAL_BOUNDARIES,
    EXERCISE_TIMER_ACTIVITIES,
    HEALTH_NEED_GUIDES,
    HYDRATION_EDUCATION,
    LIFESTYLE_GROUPS,
    SAFETY_PRINCIPLES,
    SLEEP_RECOVERY_EDUCATION,
)
from data.regional_foods import REGIONAL_FOODS
from services.exercise_recommender import ExerciseRecommender
from services.fitness_calculators import FitnessCalculators
from services.food_recommender import (
    FoodRecommender,
    LiveFoodDataProviderStub,
    StaticRegionalFoodProvider,
)
from services.location_service import LocationService
from services.user_preferences import UserPreferences, normalize_preferences

SESSION_PREFS_KEY = "mahadev_wellness_prefs"


def create_app(config_class: type[AppConfig] = AppConfig) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    if config_class.EXTERNAL_FOOD_API_ENABLED and config_class.EXTERNAL_FOOD_API_ENDPOINT:
        food_provider = LiveFoodDataProviderStub(config_class.EXTERNAL_FOOD_API_ENDPOINT)
    else:
        food_provider = StaticRegionalFoodProvider()

    location_service = LocationService()
    food_recommender = FoodRecommender(provider=food_provider)
    exercise_recommender = ExerciseRecommender()

    def _prefs_from_request_or_session() -> UserPreferences:
        payload = request.get_json(silent=True)
        if isinstance(payload, dict) and payload:
            prefs = normalize_preferences(payload)
            session[SESSION_PREFS_KEY] = prefs.to_session_safe_dict()
            return prefs
        saved = session.get(SESSION_PREFS_KEY)
        return normalize_preferences(saved if isinstance(saved, dict) else {})

    @app.get("/")
    def index() -> str:
        return render_template(
            "index.html",
            app_title=app.config["APP_TITLE"],
            app_subtitle=app.config["APP_SUBTITLE"],
            brand_name=app.config["BRAND_NAME"],
            provenance_notice=app.config["PROVENANCE_NOTICE"],
        )

    @app.get("/api/health")
    def api_health() -> Any:
        return jsonify(
            {
                "status": "ok",
                "app_title": app.config["APP_TITLE"],
                "app_subtitle": app.config["APP_SUBTITLE"],
                "brand_name": app.config["BRAND_NAME"],
                "data_source_mode": app.config["DATA_SOURCE_MODE"],
                "live_price_data_available": app.config["LIVE_PRICE_DATA_AVAILABLE"],
                "external_food_api_enabled": app.config["EXTERNAL_FOOD_API_ENABLED"],
                "external_price_api_enabled": app.config["EXTERNAL_PRICE_API_ENABLED"],
                "provenance_notice": app.config["PROVENANCE_NOTICE"],
            }
        )

    @app.get("/api/options")
    def api_options() -> Any:
        return jsonify(
            {
                "lifestyle_groups": LIFESTYLE_GROUPS,
                "dietary_traditions": DIETARY_TRADITIONS,
                "allergens": ALLERGEN_DEFINITIONS,
                "exercise_timer_activities": EXERCISE_TIMER_ACTIVITIES,
                "locations": location_service.get_hierarchy(),
                "catalog_foods": [
                    {
                        "id": f["id"],
                        "name": f["name"],
                        "macro_regions": f["macro_regions"],
                        "category": f.get("category", "grains_millets"),
                        "approx_calories": f.get("approx_calories", 200),
                        "serving_label": f.get("serving_label", "1 serving"),
                        "diet_tags": f["diet_tags"],
                        "allergens": f.get("allergens", []),
                    }
                    for f in REGIONAL_FOODS
                ],
                "provenance_notice": app.config["PROVENANCE_NOTICE"],
            }
        )

    @app.get("/api/locations")
    def api_locations() -> Any:
        return jsonify(location_service.get_hierarchy())

    @app.post("/api/location/resolve")
    def api_resolve_location() -> Any:
        payload = request.get_json(silent=True) or {}
        try:
            lat = float(payload.get("latitude"))
            lon = float(payload.get("longitude"))
        except (TypeError, ValueError):
            return jsonify(location_service._fallback_response(
                "Invalid coordinates provided. Switched gracefully to manual selection."
            ))
        return jsonify(location_service.resolve_coordinates(lat, lon))

    @app.get("/api/education")
    def api_education() -> Any:
        return jsonify(
            {
                "health_need_guides": HEALTH_NEED_GUIDES,
                "hydration_education": HYDRATION_EDUCATION,
                "sleep_recovery_education": SLEEP_RECOVERY_EDUCATION,
                "boundaries": EDUCATIONAL_VS_CLINICAL_BOUNDARIES,
                "safety_principles": SAFETY_PRINCIPLES,
                "cultural_respect_charter": CULTURAL_RESPECT_CHARTER,
            }
        )

    @app.get("/api/preferences")
    def api_get_preferences() -> Any:
        saved = session.get(SESSION_PREFS_KEY)
        prefs = normalize_preferences(saved if isinstance(saved, dict) else {})
        return jsonify({"preferences": prefs.to_dict()})

    @app.post("/api/preferences")
    def api_save_preferences() -> Any:
        payload = request.get_json(silent=True)
        if payload is not None and not isinstance(payload, dict):
            return jsonify({"error": "Preferences payload must be a JSON object."}), 400
        prefs = normalize_preferences(payload or {})
        session[SESSION_PREFS_KEY] = prefs.to_session_safe_dict()
        return jsonify({"preferences": prefs.to_dict(), "saved": True})

    @app.delete("/api/preferences")
    def api_clear_preferences() -> Any:
        session.pop(SESSION_PREFS_KEY, None)
        return jsonify({"preferences": UserPreferences().to_dict(), "cleared": True})

    @app.post("/api/food-guide")
    def api_food_guide() -> Any:
        prefs = _prefs_from_request_or_session()
        return jsonify({"preferences": prefs.to_dict(), "food_guide": food_recommender.recommend(prefs)})

    @app.post("/api/exercise-guide")
    def api_exercise_guide() -> Any:
        prefs = _prefs_from_request_or_session()
        return jsonify({"preferences": prefs.to_dict(), "exercise_guide": exercise_recommender.recommend(prefs)})

    @app.post("/api/daily-planner")
    def api_daily_planner() -> Any:
        prefs = _prefs_from_request_or_session()
        food_guide = food_recommender.recommend(prefs)
        exercise_guide = exercise_recommender.recommend(prefs)
        planner = exercise_recommender.build_daily_planner(prefs, food_guide, exercise_guide)
        return jsonify({"preferences": prefs.to_dict(), "daily_planner": planner})

    @app.post("/api/local-explorer")
    def api_local_explorer() -> Any:
        prefs = _prefs_from_request_or_session()
        return jsonify({"preferences": prefs.to_dict(), "local_explorer": location_service.explore_local_foods(prefs)})

    @app.post("/api/calculators/bmi")
    def api_calculator_bmi() -> Any:
        payload = request.get_json(silent=True)
        if payload is not None and not isinstance(payload, dict):
            return jsonify({"error": "BMI payload must be a JSON object."}), 400
        return jsonify(FitnessCalculators.calculate_bmi(payload or {}))

    @app.post("/api/calculators/exercise-duration")
    def api_calculator_exercise_duration() -> Any:
        payload = request.get_json(silent=True)
        if payload is not None and not isinstance(payload, dict):
            return jsonify({"error": "Exercise duration payload must be a JSON object."}), 400
        return jsonify(FitnessCalculators.calculate_exercise_duration(payload or {}))

    @app.post("/api/calculate-calories")
    def api_calculate_calories() -> Any:
        payload = request.get_json(silent=True)
        if payload is not None and not isinstance(payload, dict):
            return jsonify({"error": "Calorie calculator payload must be a JSON object."}), 400
        return jsonify(FitnessCalculators.calculate_calories(payload or {}))

    @app.post("/api/calculators/evaluate")
    def api_calculator_evaluate() -> Any:
        payload = request.get_json(silent=True)
        if payload is not None and not isinstance(payload, dict):
            return jsonify({"error": "Calculator payload must be a JSON object."}), 400
        return jsonify(FitnessCalculators.evaluate(payload or {}))

    @app.post("/api/recommendations")
    def api_recommendations() -> Any:
        prefs = _prefs_from_request_or_session()
        food_guide = food_recommender.recommend(prefs)
        exercise_guide = exercise_recommender.recommend(prefs)
        daily_planner = exercise_recommender.build_daily_planner(prefs, food_guide, exercise_guide)
        local_explorer = location_service.explore_local_foods(prefs)
        return jsonify(
            {
                "preferences": prefs.to_dict(),
                "food_guide": food_guide,
                "exercise_guide": exercise_guide,
                "daily_planner": daily_planner,
                "local_explorer": local_explorer,
                "safety_disclaimer": app.config["PROVENANCE_NOTICE"],
            }
        )

    @app.errorhandler(404)
    def handle_not_found(err: Any) -> Any:
        if request.path.startswith("/api/"):
            return jsonify({"error": "API endpoint not found."}), 404
        return render_template(
            "index.html",
            app_title=app.config["APP_TITLE"],
            app_subtitle=app.config["APP_SUBTITLE"],
            brand_name=app.config["BRAND_NAME"],
            provenance_notice=app.config["PROVENANCE_NOTICE"],
        ), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=AppConfig.HOST,
        port=AppConfig.PORT,
        debug=AppConfig.DEBUG,
    )
