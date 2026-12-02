"""
Random test data around Philadelphia.

PLACEHOLDER so the API and tests work today. Mo owns the real data
generator - replace the body of generate() but keep its signature and
the output format, and everything else keeps working.

    generate(num_patients, num_providers, seed) -> {"patients": [...], "providers": [...]}
"""

from __future__ import annotations

import random

# Rough bounding box of Philadelphia.
LAT_RANGE = (39.88, 40.10)
LNG_RANGE = (-75.26, -75.02)

INSURANCE = ["medicaid", "medicare", "private", "uninsured"]
INSURANCE_WEIGHTS = [0.30, 0.20, 0.38, 0.12]
LANGUAGES = ["english", "spanish", "mandarin", "vietnamese"]
LANGUAGE_WEIGHTS = [0.75, 0.15, 0.05, 0.05]

BASE_PRICE = {"medicaid": 5, "medicare": 15, "private": 45, "uninsured": 110}


def generate(num_patients: int = 40, num_providers: int = 8, seed: int | None = None) -> dict:
    rng = random.Random(seed)

    patients = []
    for i in range(num_patients):
        patients.append({
            "id": f"P{i + 1}",
            "lat": round(rng.uniform(*LAT_RANGE), 5),
            "lng": round(rng.uniform(*LNG_RANGE), 5),
            "insurance": rng.choices(INSURANCE, INSURANCE_WEIGHTS)[0],
            "language": rng.choices(LANGUAGES, LANGUAGE_WEIGHTS)[0],
            "urgency": rng.choices([1, 2, 3], [0.6, 0.3, 0.1])[0],
        })

    providers = []
    for j in range(num_providers):
        accepts = sorted(set(rng.sample(INSURANCE, rng.randint(2, 4))))
        languages = ["english"] + rng.sample(LANGUAGES[1:], rng.randint(0, 2))
        providers.append({
            "id": f"D{j + 1}",
            "lat": round(rng.uniform(*LAT_RANGE), 5),
            "lng": round(rng.uniform(*LNG_RANGE), 5),
            "accepts": accepts,
            "languages": languages,
            "capacity": rng.randint(2, 8),
            "price": {ins: round(BASE_PRICE[ins] * rng.uniform(0.5, 1.5), 2) for ins in accepts},
        })

    return {"patients": patients, "providers": providers}
