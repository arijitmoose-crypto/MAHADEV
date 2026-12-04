"""Configuration & extensible provider interfaces for MY FOOD, MY FITNESS."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:
    """Application settings with strict data-provenance and privacy defaults."""

    APP_TITLE: str = "MY FOOD, MY FITNESS"
    APP_SUBTITLE: str = "HEALTH GUIDANCE FOR EVERYONE"
    BRAND_NAME: str = "MAHADEV HEALTH CARE"
    SECRET_KEY: str = os.environ.get(
        "MAHADEV_SECRET_KEY",
        "dev-local-session-key-change-in-production",
    )
    DEBUG: bool = os.environ.get("FLASK_DEBUG", "0") == "1"
    HOST: str = os.environ.get("FLASK_HOST", "127.0.0.1")
    PORT: int = int(os.environ.get("FLASK_PORT", "5000"))

    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "Lax"

    # Data provenance & extensible live provider hooks
    DATA_SOURCE_MODE: str = "curated_educational_reference"
    EXTERNAL_FOOD_API_ENABLED: bool = (
        os.environ.get("EXTERNAL_FOOD_API_ENABLED", "false").lower() == "true"
    )
    EXTERNAL_FOOD_API_ENDPOINT: str = os.environ.get("EXTERNAL_FOOD_API_ENDPOINT", "")
    EXTERNAL_PRICE_API_ENABLED: bool = (
        os.environ.get("EXTERNAL_PRICE_API_ENABLED", "false").lower() == "true"
    )
    EXTERNAL_PRICE_API_ENDPOINT: str = os.environ.get("EXTERNAL_PRICE_API_ENDPOINT", "")
    EXTERNAL_LOCATION_API_ENABLED: bool = (
        os.environ.get("EXTERNAL_LOCATION_API_ENABLED", "false").lower() == "true"
    )
    EXTERNAL_LOCATION_API_ENDPOINT: str = os.environ.get(
        "EXTERNAL_LOCATION_API_ENDPOINT", ""
    )

    LIVE_PRICE_DATA_AVAILABLE: bool = False
    PROVENANCE_NOTICE: str = (
        "Regional food items are presented as typical regional examples for general "
        "wellness education. This platform never invents current market prices or claims "
        "real-time local stock unless you select foods available near you or connect a "
        "verified data provider."
    )
