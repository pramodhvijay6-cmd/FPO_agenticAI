import json
import random

# -------------------------
# MASTER ENUMS
# -------------------------

crop_categories = {
    "Cereal": [
        "Rice", "Wheat", "Maize", "Barley", "Sorghum",
        "Pearl Millet", "Finger Millet", "Foxtail Millet",
        "Little Millet", "Barnyard Millet"
    ],
    "Pulse": [
        "Chickpea", "Pigeon Pea", "Green Gram",
        "Black Gram", "Lentil", "Field Pea", "Horse Gram"
    ],
    "Oilseed": [
        "Soybean", "Groundnut", "Mustard",
        "Sunflower", "Sesame", "Castor"
    ],
    "Vegetable": [
        "Tomato", "Onion", "Potato", "Brinjal",
        "Cabbage", "Cauliflower", "Carrot",
        "Chili", "Capsicum", "Okra"
    ],
    "Fruit": [
        "Mango", "Banana", "Papaya",
        "Guava", "Pomegranate", "Apple"
    ],
    "Spice": [
        "Turmeric", "Coriander", "Cumin",
        "Black Pepper", "Cardamom"
    ],
    "Plantation": [
        "Sugarcane", "Tea", "Coffee",
        "Rubber", "Coconut"
    ]
}

soil_types = [
    "Black Cotton Soil",
    "Red Soil",
    "Loamy Soil",
    "Alluvial Soil",
    "Sandy Loam",
    "Clay Loam"
]

irrigation_types = ["Canal", "Borewell", "Drip", "Rainfed"]

seasons = ["KHARIF", "RABI", "SUMMER", "PERENNIAL"]

states = [
    "Tamil Nadu", "Punjab", "Maharashtra",
    "Karnataka", "Uttar Pradesh"
]

# -------------------------
# VARIETY GENERATOR
# -------------------------

def generate_varieties():
    base_names = ["Hybrid Plus", "Premium Gold", "Standard", "Desi"]
    varieties = {}

    for name in base_names:
        varieties[name] = {
            "seed_rate_multiplier": round(random.uniform(0.8, 1.2), 2),
            "yield_multiplier": round(random.uniform(0.9, 1.3), 2),
            "cost_multiplier": round(random.uniform(0.8, 1.5), 2),
            "disease_resistance_index": round(random.uniform(0.5, 0.95), 2)
        }

    return varieties


# -------------------------
# CROP CONFIG GENERATOR
# -------------------------

def generate_crop_config():

    crops = {}

    for category, crop_list in crop_categories.items():
        for crop in crop_list:

            crops[crop] = {
                "category": category,
                "duration_days": random.randint(80, 360),
                "water_requirement": random.choice(["low", "medium", "high", "very_high"]),
                "season": random.sample(seasons, k=random.randint(1, 2)),
                "suitable_soil": random.sample(soil_types, k=3),
                "irrigation_options": irrigation_types,

                "base_input_config": {
                    "seed_rate_per_acre": round(random.uniform(5, 100), 2),
                    "seed_unit": "kg",
                    "fertilizers": {
                        "urea_kg_per_acre": round(random.uniform(10, 120), 2),
                        "dap_kg_per_acre": round(random.uniform(10, 80), 2),
                        "potash_kg_per_acre": round(random.uniform(5, 60), 2)
                    },
                    "pesticide_liters_per_acre": round(random.uniform(1, 6), 2)
                },

                "yield_profile": {
                    "base_yield_per_acre": round(random.uniform(5, 30), 2),
                    "yield_unit": "quintal"
                },

                "price_profile": {
                    "base_market_price_per_unit": random.randint(1500, 8000),
                    "msp": random.randint(1500, 7000)
                },

                "state_yield_modifiers": {
                    state: round(random.uniform(0.85, 1.25), 2)
                    for state in states
                },

                "district_price_variation_range": {
                    "min_multiplier": 0.9,
                    "max_multiplier": 1.3
                },

                "irrigation_cost_range": {
                    "Canal": [1000, 2000],
                    "Borewell": [2000, 3500],
                    "Drip": [3000, 5000],
                    "Rainfed": [500, 1200]
                },

                "pest_profile": {
                    "common_pests": [
                        "Stem Borer",
                        "Aphids",
                        "Leaf Miner"
                    ],
                    "severity_index_range": [2, 9]
                },

                "climate_risk_profile": {
                    "drought_risk": round(random.uniform(0.1, 0.8), 2),
                    "flood_risk": round(random.uniform(0.1, 0.8), 2),
                    "heat_stress_risk": round(random.uniform(0.1, 0.8), 2)
                },

                "subsidy_eligibility": {
                    "pmfby": True,
                    "drip_irrigation_subsidy_percent": random.choice([40, 50, 60]),
                    "organic_transition_support": random.choice([True, False])
                },

                "seed_varieties": generate_varieties()
            }

    return crops


# -------------------------
# BUILD FULL CONFIG
# -------------------------

crop_config = {
    "version": "3.0",
    "last_updated": "2026-02-23",
    "total_crop_count": 0,
    "crops": generate_crop_config()
}

crop_config["total_crop_count"] = len(crop_config["crops"])

with open("expanded_crop_config.json", "w") as f:
    json.dump(crop_config, f, indent=4)

print("Crop configuration generated.")
print("Total crops:", crop_config["total_crop_count"])