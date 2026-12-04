"""Service layer exports for MY FOOD, MY FITNESS."""

from .exercise_recommender import ExerciseRecommender
from .fitness_calculators import BMIInputs, FitnessCalculators, parse_bmi_inputs
from .food_recommender import (
    FoodDataProvider,
    FoodRecommender,
    LiveFoodDataProviderStub,
    StaticRegionalFoodProvider,
)
from .location_service import LocationProvider, LocationService
from .user_preferences import UserPreferences, normalize_preferences

__all__ = [
    "BMIInputs",
    "ExerciseRecommender",
    "FitnessCalculators",
    "FoodDataProvider",
    "FoodRecommender",
    "LiveFoodDataProviderStub",
    "LocationProvider",
    "LocationService",
    "StaticRegionalFoodProvider",
    "UserPreferences",
    "normalize_preferences",
    "parse_bmi_inputs",
]
