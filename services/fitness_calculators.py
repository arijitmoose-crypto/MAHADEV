"""Educational BMI Calculator & Step/Individual Exercise Duration Calculator.

Privacy & Clinical Integrity:
- Biometrics (height, weight) are NEVER persisted on disk or server sessions.
- Supports Metric (kg, cm) and Imperial (lbs, ft, in) units for BMI.
- Uses non-judgmental public-health reference ranges and explains limitations.
- Calculates recommended target minutes & step-equivalents per individual exercise.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from data.educational_content import EXERCISE_TIMER_ACTIVITIES

ACTIVITY_MAP: dict[str, dict[str, Any]] = {
    item["id"]: item for item in EXERCISE_TIMER_ACTIVITIES
}

INTENSITY_MULTIPLIERS: dict[str, dict[str, Any]] = {
    "gentle": {"duration_mult": 0.75, "cadence_mult": 0.85, "label": "Gentle / Conversational"},
    "moderate": {"duration_mult": 1.0, "cadence_mult": 1.0, "label": "Moderate Steady"},
    "vigorous": {"duration_mult": 1.15, "cadence_mult": 1.2, "label": "Vigorous (Experienced Only)"},
}

AGE_DURATION_MULTIPLIERS: dict[str, float] = {
    "child": 0.9,
    "teenager": 1.1,
    "adult": 1.0,
    "older_adult": 0.8,
    "unspecified": 1.0,
}

FITNESS_LEVEL_MULTIPLIERS: dict[str, float] = {
    "sedentary": 0.7,
    "light": 0.85,
    "moderate": 1.0,
    "heavy_active": 1.15,
}


@dataclass(frozen=True)
class BMIInputs:
    weight_kg: float | None = None
    height_cm: float | None = None
    age_group: str = "adult"
    health_contexts: tuple[str, ...] = ()
    unit_system: str = "metric"


def _to_float(val: Any) -> float | None:
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def parse_bmi_inputs(raw: dict[str, Any] | None) -> BMIInputs:
    if not isinstance(raw, dict):
        return BMIInputs()

    unit = str(raw.get("unit_system") or "metric").lower()
    if unit not in {"metric", "imperial"}:
        unit = "metric"

    weight_kg: float | None = None
    height_cm: float | None = None

    if unit == "imperial":
        lbs = _to_float(raw.get("weight_lbs"))
        feet = _to_float(raw.get("height_ft")) or 0.0
        inches = _to_float(raw.get("height_in")) or 0.0
        total_inches = (feet * 12.0) + inches
        if lbs is not None and 30.0 <= lbs <= 770.0:
            weight_kg = lbs * 0.45359237
        if 20.0 <= total_inches <= 102.0:
            height_cm = total_inches * 2.54
    else:
        w = _to_float(raw.get("weight_kg"))
        h = _to_float(raw.get("height_cm"))
        if w is not None and 15.0 <= w <= 350.0:
            weight_kg = w
        if h is not None and 50.0 <= h <= 260.0:
            height_cm = h

    age_group = str(raw.get("age_group") or "adult")
    contexts = tuple(str(c) for c in (raw.get("health_contexts") or []) if isinstance(c, str))

    return BMIInputs(
        weight_kg=weight_kg,
        height_cm=height_cm,
        age_group=age_group,
        health_contexts=contexts,
        unit_system=unit,
    )


class FitnessCalculators:
    """Stateless educational calculators with clear rationales and safety boundaries."""

    @staticmethod
    def calculate_bmi(raw: dict[str, Any] | None) -> dict[str, Any]:
        inputs = parse_bmi_inputs(raw)
        scale_bands = [
            {"id": "underweight", "label": "Underweight (< 18.5)", "range": "< 18.5"},
            {"id": "standard", "label": "Standard Reference Range (18.5 – 24.9)", "range": "18.5 – 24.9"},
            {"id": "overweight", "label": "Overweight (25.0 – 29.9)", "range": "25.0 – 29.9"},
            {"id": "obesity", "label": "Obesity Reference Range (≥ 30.0)", "range": "≥ 30.0"},
        ]

        if inputs.height_cm is None or inputs.weight_kg is None:
            return {
                "provided": False,
                "bmi_value": None,
                "category_id": "skipped",
                "category_label": "Skipped (Optional)",
                "outside_standard_range": False,
                "scale_bands": scale_bands,
                "why_explained": (
                    "Height and weight are optional. Every body deserves respectful nourishment and "
                    "joyful movement regardless of whether you enter numbers."
                ),
                "limitations_note": (
                    "BMI is a simple weight-to-height ratio (kg/m²). It does not measure body fat "
                    "distribution, muscle mass, bone density, pregnancy, or pediatric growth charts."
                ),
                "next_steps_education": (
                    "Explore balanced local meals and comfortable movement in the Food & Exercise tabs."
                ),
                "clinical_referral": None,
            }

        height_m = inputs.height_cm / 100.0
        bmi = round(inputs.weight_kg / (height_m * height_m), 1)

        if "pregnancy_complications" in inputs.health_contexts:
            return {
                "provided": True,
                "bmi_value": bmi,
                "category_id": "pregnancy_na",
                "category_label": "Pregnancy Context (Adult BMI Cutoffs Do Not Apply)",
                "outside_standard_range": False,
                "scale_bands": scale_bands,
                "why_explained": (
                    "During pregnancy, weight reflects the baby, placenta, amniotic fluid, and "
                    "healthy maternal blood volume—so adult BMI cutoffs do not apply."
                ),
                "limitations_note": "Pregnancy nutrition and weight tracking belong exclusively with your obstetric team.",
                "next_steps_education": "Focus on freshly cooked food-safe meals and obstetric-cleared gentle movement.",
                "clinical_referral": "Consult your obstetrician, midwife, or prenatal Registered Dietitian.",
            }

        if inputs.age_group in {"child", "teenager"}:
            return {
                "provided": True,
                "bmi_value": bmi,
                "category_id": "pediatric_na",
                "category_label": "Child / Teenager (Pediatric Growth Charts Required)",
                "outside_standard_range": False,
                "scale_bands": scale_bands,
                "why_explained": (
                    f"Calculated raw ratio is {bmi} kg/m², but for children and teenagers, BMI must be "
                    "plotted on age- and sex-specific pediatric percentile charts."
                ),
                "limitations_note": "Adult BMI labels never apply to growing children or adolescents.",
                "next_steps_education": "Support colorful family meals and active play—never adult dieting.",
                "clinical_referral": "Consult a pediatrician or pediatric Registered Dietitian for growth-chart evaluation.",
            }

        outside = False
        clinical_referral: str | None = None
        if bmi < 18.5:
            cat_id = "underweight"
            cat_label = "Underweight (< 18.5 kg/m²)"
            outside = True
            why = (
                f"Computed as {round(inputs.weight_kg, 1)} kg ÷ ({round(height_m, 2)} m)² = {bmi}. "
                "This falls below the standard WHO adult reference range."
            )
            next_steps = "Prioritize regular nourishing meals combining grains, dals/proteins, healthy fats like groundnuts/sesame, and gentle strength."
            clinical_referral = (
                "For readings below 18.5, consult a physician or Registered Dietitian to check nutrient "
                "adequacy, appetite, or underlying medical factors."
            )
        elif bmi < 25.0:
            cat_id = "standard"
            cat_label = "Standard Reference Range (18.5 – 24.9 kg/m²)"
            why = (
                f"Computed as {round(inputs.weight_kg, 1)} kg ÷ ({round(height_m, 2)} m)² = {bmi}. "
                "This sits within the general WHO adult reference band (note: Indian/South Asian public-health "
                "discussions also look at waist comfort and metabolic labs alongside BMI)."
            )
            next_steps = "Maintain steady home meals, diverse seasonal produce, and enjoyable regular movement."
        elif bmi < 30.0:
            cat_id = "overweight"
            cat_label = "Overweight Reference Range (25.0 – 29.9 kg/m²)"
            outside = True
            why = (
                f"Computed as {round(inputs.weight_kg, 1)} kg ÷ ({round(height_m, 2)} m)² = {bmi}. "
                "Remember: BMI cannot tell higher muscle mass from body fat, nor does it judge your health habits or dignity."
            )
            next_steps = "Focus on joyful, joint-friendly movement and balanced local meals—avoid crash diets or calorie starvation."
            clinical_referral = (
                "Consider consulting a qualified physician or Registered Dietitian for holistic metabolic checks "
                "rather than attempting restrictive dieting."
            )
        else:
            cat_id = "obesity"
            cat_label = "Obesity Reference Range (≥ 30.0 kg/m²)"
            outside = True
            why = (
                f"Computed as {round(inputs.weight_kg, 1)} kg ÷ ({round(height_m, 2)} m)² = {bmi}. "
                "This is a non-judgmental screening number only—many factors (genetics, medications, sleep, "
                "stress, mobility) influence body weight."
            )
            next_steps = "Choose comfortable, low-impact movement (walking, seated mobility) and nourishing whole meals."
            clinical_referral = (
                "For readings ≥ 30.0, partner with a physician, Registered Dietitian, and adapted-movement "
                "specialist for safe, supportive care without crash diets."
            )

        return {
            "provided": True,
            "bmi_value": bmi,
            "category_id": cat_id,
            "category_label": cat_label,
            "outside_standard_range": outside,
            "scale_bands": scale_bands,
            "why_explained": why,
            "limitations_note": (
                "BMI does not measure body fat distribution, muscle mass, bone density, hydration, or "
                "age-related body changes, and never measures personal worth."
            ),
            "next_steps_education": next_steps,
            "clinical_referral": clinical_referral,
        }

    @staticmethod
    def calculate_exercise_duration(raw: dict[str, Any] | None) -> dict[str, Any]:
        """Calculate recommended duration, warm-up/main/cool-down, and estimated steps."""
        data = raw if isinstance(raw, dict) else {}
        activity_id = str(data.get("activity_id") or "gentle_walking")
        activity = ACTIVITY_MAP.get(activity_id, ACTIVITY_MAP["gentle_walking"])

        intensity = str(data.get("intensity") or "moderate").lower()
        if intensity not in INTENSITY_MULTIPLIERS:
            intensity = "moderate"

        age_group = str(data.get("age_group") or "adult")
        fitness_level = str(data.get("fitness_level") or "light")

        i_cfg = INTENSITY_MULTIPLIERS[intensity]
        age_mult = AGE_DURATION_MULTIPLIERS.get(age_group, 1.0)
        fit_mult = FITNESS_LEVEL_MULTIPLIERS.get(fitness_level, 0.85)

        raw_minutes = activity["base_minutes"] * i_cfg["duration_mult"] * age_mult * fit_mult
        target_minutes = max(10, min(60, int(round(raw_minutes / 5.0) * 5)))

        warmup_min = 3 if target_minutes <= 15 else 5
        cooldown_min = 2 if target_minutes <= 15 else 5
        main_min = max(5, target_minutes - warmup_min - cooldown_min)

        cadence = round(activity["steps_per_min"] * i_cfg["cadence_mult"])
        estimated_steps = cadence * target_minutes

        return {
            "activity_id": activity["id"],
            "activity_label": activity["label"],
            "intensity": intensity,
            "intensity_label": i_cfg["label"],
            "age_group": age_group,
            "fitness_level": fitness_level,
            "target_minutes": target_minutes,
            "breakdown": {
                "warmup_minutes": warmup_min,
                "main_minutes": main_min,
                "cooldown_minutes": cooldown_min,
            },
            "steps_per_minute": cadence,
            "estimated_steps": estimated_steps,
            "why_explained": (
                f"For {activity['label']} at a {i_cfg['label'].lower()} pace ({age_group.replace('_', ' ')} age group, "
                f"{fitness_level.replace('_', ' ')} baseline), {target_minutes} total minutes balances steady "
                "benefits with safe joint recovery—including dedicated warm-up and cool-down."
            ),
            "safety_and_rest_advice": (
                "If this feels tiring, split into two shorter 10-minute sessions and take rest days between "
                "vigorous days. Stop upon pain, dizziness, or breathlessness."
            ),
        }

    @staticmethod
    def evaluate(raw: dict[str, Any] | None) -> dict[str, Any]:
        """Unified helper returning both BMI and Exercise Duration references."""
        payload = raw if isinstance(raw, dict) else {}
        return {
            "privacy_notice": (
                "Optional height and weight inputs are computed ephemerally and never saved on the server."
            ),
            "bmi_reference": FitnessCalculators.calculate_bmi(payload),
            "exercise_duration": FitnessCalculators.calculate_exercise_duration(payload),
        }
