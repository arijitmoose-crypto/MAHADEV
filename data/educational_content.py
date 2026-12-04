"""Educational health-need guides, 16 lifestyle groups, movement library & boundaries.

Grounded in general public-health literacy (WHO & ICMR-NIN dietary and physical
activity concepts) while enforcing strict clinical separation:
- General Educational Wellness Guidance != Medically Supervised Nutrition/Exercise.
"""

from __future__ import annotations

from typing import Any

LIFESTYLE_GROUPS: list[dict[str, str]] = [
    {"id": "students", "label": "Students", "focus": "Affordable, quick-prep brain & study stamina"},
    {"id": "office_workers", "label": "Office Workers", "focus": "Desk-break mobility & steady midday energy"},
    {"id": "farmers", "label": "Farmers", "focus": "Sustained outdoor energy, hydration & joint recovery"},
    {"id": "manual_labourers", "label": "Manual Labourers", "focus": "Hearty staple carbs + pulses, hydration & back care"},
    {"id": "homemakers", "label": "Homemakers", "focus": "Practical family-meal pacing & personal movement breaks"},
    {"id": "pregnant_people", "label": "Pregnant People", "focus": "Food safety, gentle nutrient density & obstetric clearance"},
    {"id": "breastfeeding_mothers", "label": "Breastfeeding Mothers", "focus": "Warm nourishing meals, hydration & gentle recovery"},
    {"id": "athletes", "label": "Athletes", "focus": "Carbohydrate + protein meal timing & structured recovery"},
    {"id": "gym_users", "label": "Gym Users", "focus": "Whole-food protein pairings without supplement reliance"},
    {"id": "fitness_beginners", "label": "Fitness Beginners", "focus": "Gradual, approachable meals & joyful starter movement"},
    {"id": "children", "label": "Children", "focus": "Colorful family meals & active play (no adult dieting)"},
    {"id": "teenagers", "label": "Teenagers", "focus": "Growth-supporting calcium, iron, protein & active sports"},
    {"id": "adults", "label": "Adults", "focus": "Balanced everyday home thalis & regular movement"},
    {"id": "elderly_people", "label": "Elderly People", "focus": "Easy-to-chew protein, calcium & fall-prevention balance"},
    {"id": "people_with_disabilities", "label": "People with Disabilities", "focus": "Accessible meal prep & seated/adapted movement"},
    {"id": "sedentary_lifestyles", "label": "Sedentary Lifestyles", "focus": "Light circulation breaks & fiber-rich everyday meals"},
]

DIETARY_TRADITIONS: list[dict[str, str]] = [
    {"id": "no_preference", "label": "No Specific Preference (Show Diverse Options)", "description": "Shows balanced plant, dairy, egg, and regional options."},
    {"id": "vegetarian", "label": "Vegetarian", "description": "Plant staples, grains, pulses, vegetables, fruits, and dairy."},
    {"id": "vegan", "label": "Vegan (Plant-Only)", "description": "Excludes meat, fish, eggs, and all dairy/ghee."},
    {"id": "eggetarian", "label": "Eggetarian", "description": "Vegetarian staples plus thoroughly cooked eggs."},
    {"id": "non_vegetarian", "label": "Non-Vegetarian", "description": "Includes regional plant staples, dairy, eggs, and fish/proteins."},
    {"id": "jain", "label": "Jain Dietary Tradition", "description": "Strictly excludes meat, fish, eggs, root/underground vegetables, onion/garlic, and overnight fermented batters."},
]

ALLERGEN_DEFINITIONS: list[dict[str, str]] = [
    {"id": "dairy", "label": "Dairy / Milk / Curd / Ghee"},
    {"id": "gluten", "label": "Gluten / Wheat"},
    {"id": "peanuts", "label": "Peanuts / Groundnuts"},
    {"id": "tree_nuts", "label": "Tree Nuts"},
    {"id": "soy", "label": "Soybeans"},
    {"id": "sesame", "label": "Sesame (Til)"},
    {"id": "mustard", "label": "Mustard Seeds / Oil"},
    {"id": "eggs", "label": "Eggs"},
    {"id": "fish", "label": "Fish"},
    {"id": "shellfish", "label": "Shellfish"},
]

SAFETY_PRINCIPLES: list[dict[str, str]] = [
    {
        "title": "Public-Health Education Only — Never Diagnosis or Prescription",
        "detail": (
            "Inspired by WHO and ICMR-NIN general nutrition & activity principles, this tool "
            "explains everyday food balance and movement literacy. It never diagnoses illness or "
            "writes therapeutic meal or exercise prescriptions."
        ),
    },
    {
        "title": "No Calorie Restriction, Crash Diets, or Body Shaming",
        "detail": (
            "We do not recommend extreme calorie deficits, promise weight loss, or judge body "
            "weight, BMI category, income level, religion, or regional eating traditions."
        ),
    },
    {
        "title": "Whole Regional Foods First — No Supplements as Meal Substitutes",
        "detail": (
            "Local grains, millets, pulses, greens, fruits, dairy, eggs, or fish come first. "
            "Supplements should never replace regular meals and require clinician guidance."
        ),
    },
    {
        "title": "Zero Hallucinated Prices or Stock",
        "detail": (
            "Regional items are clearly marked as 'typical regional examples' unless you mark "
            "them available near you or a verified provider is connected."
        ),
    },
]

CULTURAL_RESPECT_CHARTER: list[str] = [
    "All dietary traditions—including Jain, vegetarian, vegan, eggetarian, non-vegetarian, fasting, and regional family kitchens—are honored equally.",
    "Low-budget staples like dal, rice, ragi, jowar, bajra, sattu, muri, gourds, and seasonal greens are celebrated as nutritious foundations, never treated as inferior.",
    "Every profile question is optional; you may skip, edit, or clear your information anytime.",
]

EDUCATIONAL_VS_CLINICAL_BOUNDARIES: dict[str, Any] = {
    "educational_wellness_scope": {
        "heading": "General Public-Health Education (WHO / ICMR-NIN Literacy)",
        "items": [
            "Building balanced home plates combining a cereal/millet, pulse or protein food, colorful seasonal vegetables, whole fruit, modest healthy fats, and plain safe water.",
            "Adapting meal ideas to local foods, cooking time, basic stoves/hostel setups, and household budgets.",
            "Learning safe movement habits: warm-up, conversational-pace activity, seated options, and rest/sleep hygiene.",
        ],
    },
    "medically_supervised_scope": {
        "heading": "Medically Supervised Nutrition & Exercise (Seek Qualified Care)",
        "items": [
            "Diabetes, kidney disease, or heart/blood-pressure conditions: consult a physician and Registered Dietitian (RD) for individualized lab-guided nutrition and safe exertion limits.",
            "Pregnancy complications, gestational diabetes, or postpartum recovery: work directly with your obstetrician, midwife, and prenatal RD before changing diet or exercise.",
            "Food allergies, celiac disease, or severe intolerances: confirm cross-contact safety and emergency plans with an allergist or clinical dietitian.",
            "Disability, chronic pain, injury, or outside-range health/BMI readings: seek individualized guidance from a physiotherapist, adapted-movement specialist, or physician.",
        ],
    },
}

# All 11 Dedicated Health-Need Educational Guides
HEALTH_NEED_GUIDES: list[dict[str, Any]] = [
    {
        "id": "pregnancy",
        "title": "1. Pregnancy Nutrition & Movement Education",
        "public_health_focus": (
            "During pregnancy, steady nourishment from freshly cooked home meals (grains, pulses, "
            "washed leafy greens, pasteurized dairy/calcium sources, vitamin-C fruits, and safe "
            "hydration) supports maternal comfort and fetal development."
        ),
        "practical_local_examples": "Freshly cooked dal-khichdi, ragi porridge, well-washed cooked greens, pasteurized curd/chaas, thoroughly cooked eggs/low-mercury fish (if consumed).",
        "food_safety_notes": "Wash produce well, avoid raw/undercooked eggs/fish, unpasteurized dairy, and unripe papaya; take prescribed prenatal supplements (folic acid/iron) only as directed by your clinician.",
        "clinical_warning": "Mandatory Professional Care: Always follow your obstetrician, midwife, or prenatal Registered Dietitian—especially for nausea/vomiting, anemia, blood pressure changes, gestational diabetes, or exercise clearance.",
    },
    {
        "id": "breastfeeding",
        "title": "2. Breastfeeding Mothers",
        "public_health_focus": (
            "Lactation increases everyday energy, fluid, protein, and calcium needs. Warm, regular "
            "home meals and keeping safe drinking water nearby while feeding help sustain energy."
        ),
        "practical_local_examples": "Moong dal, chana/sattu, ragi/bajra, sesame (til), curd/buttermilk, gourds, seasonal fruits, and plain water.",
        "food_safety_notes": "Avoid restrictive dieting during lactation; prioritize regular nourishing snacks like roasted groundnuts/chana or fruit.",
        "clinical_warning": "Professional Care Note: Discuss persistent fatigue, milk-supply concerns, or infant food-sensitivity questions with your pediatrician, lactation consultant, or RD.",
    },
    {
        "id": "childhood_growth",
        "title": "3. Childhood Growth",
        "public_health_focus": (
            "Growing children thrive on colorful, varied family meals, active outdoor play, and "
            "adequate sleep—never adult weight-loss diets or calorie restriction."
        ),
        "practical_local_examples": "Idli-sambar, chapati-dal, ragi porridge, curd, boiled eggs (if eaten), roasted peanuts/chana (age-appropriate texture to avoid choking), seasonal fruits.",
        "food_safety_notes": "Adult BMI cutoffs do NOT apply to children; pediatric growth is evaluated using age- and sex-specific growth charts.",
        "clinical_warning": "Professional Care Note: Consult a pediatrician or pediatric Registered Dietitian for growth-chart tracking, picky-eating nutrient gaps, or food allergies.",
    },
    {
        "id": "adolescent_nutrition",
        "title": "4. Adolescent Nutrition",
        "public_health_focus": (
            "Rapid teenage growth spurts increase needs for calcium (bones), iron (energy & blood health), "
            "protein, and whole grains alongside active sports and adequate sleep."
        ),
        "practical_local_examples": "Ragi/sesame/curd for calcium; chana/rajma/greens + vitamin-C fruit (guava/amla/lemon) for iron; sattu or peanut-muri snacks for school/college.",
        "food_safety_notes": "Avoid skipping meals or following social-media body-image fads and unverified fitness supplements.",
        "clinical_warning": "Professional Care Note: Seek medical or dietetic care for heavy menstrual fatigue, sports injuries, growth concerns, or disordered-eating stress.",
    },
    {
        "id": "sports_nutrition",
        "title": "5. Sports Nutrition",
        "public_health_focus": (
            "Active athletes and regular exercisers perform best with steady carbohydrate fuel "
            "before activity, protein + carbohydrate recovery meals afterward, and consistent hydration."
        ),
        "practical_local_examples": "Banana or poha before training; rice/roti + dal/rajma/eggs/fish/soy + curd afterward; lemon-water or sattu sharbat for rehydration.",
        "food_safety_notes": "Whole regional foods meet everyday athletic needs for most people without relying on expensive commercial powders.",
        "clinical_warning": "Professional Care Note: Competitive athletes or people with high training loads benefit from a sports dietitian and sports physician.",
    },
    {
        "id": "healthy_ageing",
        "title": "6. Healthy Ageing",
        "public_health_focus": (
            "Maintaining muscle strength, balance, bone health, hydration, and easy-to-digest protein "
            "supports independence and fall prevention in later decades."
        ),
        "practical_local_examples": "Soft khichdi with moong dal, ragi porridge, curd/buttermilk, well-cooked gourds & greens, boiled eggs or soft fish (if consumed).",
        "food_safety_notes": "Thirst cues can soften with age—keep water within reach and favor gentle daily balance and chair-supported strength exercises.",
        "clinical_warning": "Professional Care Note: Review swallowing difficulties, unintended weight changes, medications, or balance/fall risks with a physician or physiotherapist.",
    },
    {
        "id": "anaemia_awareness",
        "title": "7. Anaemia Awareness",
        "public_health_focus": (
            "General nutrition literacy highlights iron-containing regional foods paired with vitamin-C "
            "rich foods (which help plant iron absorption), while spacing tea/coffee away from main meals."
        ),
        "practical_local_examples": "Bajra, chana/rajma, leafy greens (palak/amaranth/sarson), sesame seeds, paired with lemon juice, guava, or amla.",
        "food_safety_notes": "Food awareness alone cannot treat clinical anaemia—blood tests (hemoglobin/ferritin) are essential to identify the cause.",
        "clinical_warning": "Mandatory Medical Care: If experiencing fatigue, pallor, breathlessness, or dizziness, get medically evaluated and take prescribed iron/folate/B12 therapy only under a doctor's supervision.",
    },
    {
        "id": "diabetes_education",
        "title": "8. Diabetes Education (General Literacy Only)",
        "public_health_focus": (
            "General public-health education discusses pairing whole grains/millets with abundant fiber "
            "(vegetables, dals) and protein rather than eating large isolated portions of refined starch or sugary drinks."
        ),
        "practical_local_examples": "Jowar/bajra/wheat roti or modest rice paired with double dal/sambar, gourds, leafy greens, and short post-meal walks.",
        "food_safety_notes": "This platform NEVER generates therapeutic diabetic meal plans or alters medication doses.",
        "clinical_warning": "Mandatory Professional Care: Diabetes requires individualized medical nutrition therapy with a Registered Dietitian and physician to prevent hypoglycemia or hyperglycemia.",
    },
    {
        "id": "heart_health",
        "title": "9. Heart Health",
        "public_health_focus": (
            "WHO and ICMR-NIN guidance emphasize generous vegetables, whole grains/millets, pulses, "
            "moderating excess salt and deep-fried foods, and enjoyable regular aerobic movement."
        ),
        "practical_local_examples": "Steamed idli-sambar, jowar bhakri with greens, boiled Northeastern greens & beans, roasted groundnuts/sesame, modest regional cooking oil.",
        "food_safety_notes": "Flavor meals with cumin, coriander, ginger, and lemon so less table salt is needed.",
        "clinical_warning": "Mandatory Professional Care: Individuals with hypertension, high cholesterol, chest symptoms, or heart disease must consult a cardiologist/physician and RD for tailored targets and exercise clearance.",
    },
    {
        "id": "bone_health",
        "title": "10. Bone Health",
        "public_health_focus": (
            "Strong bones rely on dietary calcium, safe sunlight/vitamin D awareness, protein, and "
            "gentle weight-bearing or resistance movement."
        ),
        "practical_local_examples": "Ragi (finger millet), sesame seeds (til), plain curd/chaas (or calcium-rich greens like amaranth/moringa if dairy-free), plus sit-to-stand or walking.",
        "food_safety_notes": "Do not self-dose high-strength vitamin D or calcium supplements without clinician testing.",
        "clinical_warning": "Professional Care Note: Discuss osteopenia, osteoporosis, frequent fractures, or vitamin D testing with your physician.",
    },
    {
        "id": "general_healthy_eating",
        "title": "11. General Healthy Eating (ICMR-NIN / WHO Balanced Plate)",
        "public_health_focus": (
            "Aim across the day for variety: roughly half your plate from colorful vegetables and "
            "whole seasonal fruits, about a quarter from whole grains/millets, and a quarter from "
            "pulses, beans, dairy, eggs, or fish—plus plain water."
        ),
        "practical_local_examples": "Rice + dal + seasonal sabzi + curd/fruit; or chapati + rajma + saag; or muri + roasted chana + guava on busy days.",
        "food_safety_notes": "Consistency with humble home staples matters far more than expensive trendy superfoods.",
        "clinical_warning": "Professional Care Note: Any chronic illness, severe allergy, or sudden health change warrants personalized clinical evaluation.",
    },
]

HYDRATION_EDUCATION: dict[str, Any] = {
    "title": "Hydration Education",
    "principles": [
        "Plain, clean drinking water is the best everyday hydration choice.",
        "In warm weather or physical labor (farming, outdoor work, sports), sip water steadily before feeling very thirsty.",
        "Traditional home options like unsweetened buttermilk (chaas), lemon water, or thin dal broths also contribute fluids.",
        "Clinical boundary: People with kidney disease, heart failure, or physician-ordered fluid limits must follow their clinician's exact fluid allowance.",
    ],
}

SLEEP_RECOVERY_EDUCATION: dict[str, Any] = {
    "title": "Sleep & Recovery Education",
    "principles": [
        "Most adults benefit from 7–9 hours of regular sleep (children and teenagers need more) for energy, mood, and physical recovery.",
        "Keep a consistent wake/sleep rhythm when possible, dim bright screens 30 minutes before bed, and allow gentle rest days after heavy manual work or intense exercise.",
        "Persistent snoring, insomnia, or daytime exhaustion should be discussed with a healthcare professional.",
    ],
}

# Target exercises for Step & Exercise Duration Calculator + Live Exercise Timer
EXERCISE_TIMER_ACTIVITIES: list[dict[str, Any]] = [
    {"id": "gentle_walking", "label": "Gentle Walking", "steps_per_min": 85, "base_minutes": 20, "category": "walking"},
    {"id": "brisk_walking", "label": "Brisk Walking", "steps_per_min": 115, "base_minutes": 25, "category": "walking"},
    {"id": "jogging", "label": "Light Jogging", "steps_per_min": 150, "base_minutes": 20, "category": "endurance"},
    {"id": "cycling", "label": "Cycling (Moderate Pace)", "steps_per_min": 105, "base_minutes": 25, "category": "endurance"},
    {"id": "yoga_mobility", "label": "Yoga / Gentle Mobility", "steps_per_min": 45, "base_minutes": 20, "category": "mobility"},
    {"id": "beginner_bodyweight", "label": "Beginner Bodyweight Routine", "steps_per_min": 65, "base_minutes": 15, "category": "strength"},
    {"id": "strength_training", "label": "Strength Training", "steps_per_min": 60, "base_minutes": 25, "category": "strength"},
    {"id": "seated_exercises", "label": "Seated / Chair-Adapted Exercises", "steps_per_min": 35, "base_minutes": 15, "category": "adapted"},
    {"id": "household_farm_movement", "label": "Household / Farm Recovery Stretch", "steps_per_min": 40, "base_minutes": 15, "category": "recovery"},
    {"id": "recreational_sports", "label": "Recreational Sports / Active Play", "steps_per_min": 120, "base_minutes": 30, "category": "sports"},
]

MOVEMENT_LIBRARY: list[dict[str, Any]] = [
    {
        "id": "beginner_walking_starter",
        "title": "Conversational-Pace Starter Walk",
        "timer_activity_id": "gentle_walking",
        "target_groups": ["fitness_beginners", "sedentary_lifestyles", "adults", "students", "office_workers", "homemakers"],
        "equipment_needed": ["no_equipment", "basic_home", "bands_dumbbells", "gym_access"],
        "duration_minutes": 20,
        "estimated_steps": 1700,
        "intensity": "Light & Approachable",
        "how_to": "Warm up for 3 minutes walking slowly around your home, courtyard, corridor, or street; walk 14 minutes at a comfortable speaking pace; cool down 3 minutes slower.",
        "why_template": "Ideal for building daily circulation and stamina without joint overload or equipment.",
        "safety_note": "Wear supportive footwear and stop if you feel chest discomfort, sharp pain, or dizziness.",
        "requires_clinical_clearance": False,
    },
    {
        "id": "office_desk_mobility",
        "title": "Desk & Neck-Shoulder Reset + Hallway Walk",
        "timer_activity_id": "yoga_mobility",
        "target_groups": ["office_workers", "students", "sedentary_lifestyles", "homemakers"],
        "equipment_needed": ["no_equipment", "basic_home", "adaptive_seated"],
        "duration_minutes": 12,
        "estimated_steps": 540,
        "intensity": "Gentle Mobility",
        "how_to": "Perform 2 minutes shoulder rolls & gentle neck side stretches, 4 minutes seated thoracic twists and wrist circles, and 6 minutes light standing or hallway walking.",
        "why_template": "Counters prolonged sitting stiffness in neck, upper back, and hips during study or desk shifts.",
        "safety_note": "Move smoothly within a pain-free range; avoid forcing neck stretches.",
        "requires_clinical_clearance": False,
    },
    {
        "id": "farmer_manual_recovery",
        "title": "Post-Work Back, Hip & Shoulder Recovery Mobility",
        "timer_activity_id": "household_farm_movement",
        "target_groups": ["farmers", "manual_labourers", "homemakers"],
        "equipment_needed": ["no_equipment", "basic_home"],
        "duration_minutes": 15,
        "estimated_steps": 600,
        "intensity": "Restorative Recovery",
        "how_to": "Focus on rest, hydration, and gentle decompression: slow cat-cow spinal mobility, calf stretches against a wall, shoulder openers, and safe hip-hinge mechanics education (bend knees & keep loads close to the body).",
        "why_template": "Farmers and manual workers already get high physical exertion—this focuses on joint recovery and injury prevention rather than adding tiring cardio.",
        "safety_note": "Rest and rehydrate first after heavy field/manual labor; stop if back or joint pain radiates.",
        "requires_clinical_clearance": False,
    },
    {
        "id": "beginner_bodyweight_basics",
        "title": "Beginner Functional Bodyweight (Wall Push & Chair Squat)",
        "timer_activity_id": "beginner_bodyweight",
        "target_groups": ["fitness_beginners", "adults", "students", "office_workers", "teenagers"],
        "equipment_needed": ["no_equipment", "basic_home", "bands_dumbbells", "gym_access"],
        "duration_minutes": 15,
        "estimated_steps": 975,
        "intensity": "Light to Moderate",
        "how_to": "3-minute march warm-up, then 2 unhurried rounds of 8 chair sit-to-stands, 8 wall push-ups, 10 standing heel raises, and 20-second bird-dog or counter plank, followed by 3-minute stretch cool-down.",
        "why_template": "Builds everyday leg and upper-body strength safely using only a chair and wall.",
        "safety_note": "Breathe out during effort—never hold your breath; support with a sturdy chair if balance wobbles.",
        "requires_clinical_clearance": False,
    },
    {
        "id": "athlete_gym_conditioning",
        "title": "Structured Strength, Endurance & Mobility Conditioning",
        "timer_activity_id": "strength_training",
        "target_groups": ["athletes", "gym_users", "teenagers", "adults"],
        "equipment_needed": ["bands_dumbbells", "gym_access", "basic_home"],
        "duration_minutes": 30,
        "estimated_steps": 1800,
        "intensity": "Moderate to Vigorous",
        "how_to": "5-minute dynamic mobility warm-up, 20-minute alternating strength/conditioning circuit (squats/lunges, rows/band pulls, push-ups, core stability) with 60-second rest intervals, and 5-minute flexibility cool-down.",
        "why_template": "Matches higher fitness readiness with progressive strength, endurance, and planned recovery.",
        "safety_note": "Prioritize clean form over heavy loads; include rest days to prevent overtraining.",
        "requires_clinical_clearance": False,
    },
    {
        "id": "student_recreational_sports",
        "title": "Brisk Walk, Cycling, or Recreational Sports Play",
        "timer_activity_id": "recreational_sports",
        "target_groups": ["students", "children", "teenagers", "adults"],
        "equipment_needed": ["no_equipment", "basic_home", "gym_access"],
        "duration_minutes": 30,
        "estimated_steps": 3600,
        "intensity": "Moderate & Enjoyable",
        "how_to": "Warm up 5 minutes with light jogging or arm circles; enjoy 20 minutes of badminton, football, cycling, skipping, or brisk group walking; cool down 5 minutes with calf and hamstring stretches.",
        "why_template": "Social, active play boosts mood, coordination, and cardiorespiratory fitness naturally.",
        "safety_note": "Hydrate well before and after play, especially in warm weather.",
        "requires_clinical_clearance": False,
    },
    {
        "id": "senior_balance_strength",
        "title": "Senior Balance, Heel-Toe Walk & Gentle Strength",
        "timer_activity_id": "gentle_walking",
        "target_groups": ["elderly_people"],
        "equipment_needed": ["no_equipment", "basic_home", "adaptive_seated"],
        "duration_minutes": 15,
        "estimated_steps": 1100,
        "intensity": "Gentle & Balance-Focused",
        "how_to": "Hold a sturdy counter or chair back for safety: 10 slow heel raises, 10 sideways leg lifts, slow heel-to-toe tandem steps along a wall, and 8 minutes gentle indoor walking.",
        "why_template": "Supports lower-body steadiness, joint lubrication, and fall-prevention confidence.",
        "safety_note": "Keep a firm support surface within arm's reach; stop immediately if dizzy or unsteady.",
        "requires_clinical_clearance": True,
    },
    {
        "id": "pregnancy_safe_walk_pelvic",
        "title": "Pregnancy-Safe Gentle Walk & Pelvic Floor Mobility (Obstetric Clearance Req.)",
        "timer_activity_id": "yoga_mobility",
        "target_groups": ["pregnant_people", "breastfeeding_mothers"],
        "equipment_needed": ["no_equipment", "basic_home", "adaptive_seated"],
        "duration_minutes": 15,
        "estimated_steps": 675,
        "intensity": "Very Gentle",
        "how_to": "Only with obstetric/midwife approval: 10 minutes relaxed conversational walking plus seated pelvic tilts, shoulder rolls, and unforced diaphragmatic breathing (no breath-holding, avoid lying flat on back after 1st trimester).",
        "why_template": "Promotes gentle circulation and pelvic comfort while honoring prenatal safety boundaries.",
        "safety_note": "Mandatory: seek obstetric/midwife clearance before starting or changing exercise; stop immediately upon cramping, bleeding, fluid leakage, or dizziness.",
        "requires_clinical_clearance": True,
    },
    {
        "id": "seated_adapted_movement",
        "title": "Seated & Adapted Upper/Lower Mobility Session",
        "timer_activity_id": "seated_exercises",
        "target_groups": ["people_with_disabilities", "elderly_people", "sedentary_lifestyles", "office_workers"],
        "equipment_needed": ["adaptive_seated", "no_equipment", "basic_home", "bands_dumbbells"],
        "duration_minutes": 15,
        "estimated_steps": 525,
        "intensity": "Adapted & Accessible",
        "how_to": "Perform comfortably seated on a locked wheelchair or sturdy chair: rhythmic arm reaches, seated punches or band pulls, trunk side bends, and ankle/knee lifts as comfortable.",
        "why_template": "Designed for accessible movement without requiring standing balance or floor transfers.",
        "safety_note": "Lock wheelchair brakes or stabilize chair; consult a physiotherapist or adapted-movement specialist for condition-specific progressions.",
        "requires_clinical_clearance": True,
    },
]
