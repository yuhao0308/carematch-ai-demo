#!/usr/bin/env python3
"""Generate synthetic dataset: 20 clients + 50 caregivers for CareMatch AI demo."""

import json
import os
import random
import sys

# Allow imports from backend root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from faker import Faker

fake = Faker()
Faker.seed(42)
random.seed(42)

NEIGHBORHOODS = [
    "Upper West Side", "Upper East Side", "Harlem", "Chelsea",
    "Lower East Side", "Greenwich Village", "Washington Heights",
]

LANGUAGES = ["English", "Spanish", "Mandarin", "Russian", "Yiddish", "Polish", "Italian"]
SHIFTS = ["MORNING", "AFTERNOON", "EVENING", "OVERNIGHT"]
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
CARE_LEVELS = ["COMPANION", "PCA", "HHA"]
SPECIAL_CONDITIONS = ["DEMENTIA", "MOBILITY_ISSUES", "OXYGEN_THERAPY"]
CERTIFICATIONS_BY_LEVEL = {
    "HHA": ["HHA_CERTIFIED"],
    "PCA": ["PCA_CERTIFIED"],
}
EXTRA_CERTS = ["CPR", "DEMENTIA_SPECIALIST", "HOYER_LIFT_TRAINED", "ALZHEIMERS_CARE"]

# ============================================================
# Hardcoded edge-case personas from blueprint Section 6.3
# ============================================================

HARDCODED_CLIENTS = [
    {
        "id": "client_001",
        "name": "Miriam Goldstein",
        "neighborhood": "Upper East Side",
        "required_care_level": "HHA",
        "special_conditions": ["DEMENTIA"],
        "languages_spoken": ["English", "Yiddish"],
        "historical_caregivers": ["cg_002"],
        "preferences": {"gender_preference": "FEMALE"},
    },
    {
        "id": "client_002",
        "name": "Arthur Pendelton",
        "neighborhood": "Chelsea",
        "required_care_level": "PCA",
        "special_conditions": ["MOBILITY_ISSUES"],
        "languages_spoken": ["English"],
        "historical_caregivers": [],
        "preferences": {"gender_preference": "ANY"},
    },
    {
        "id": "client_003",
        "name": "Maria Hernandez",
        "neighborhood": "Washington Heights",
        "required_care_level": "HHA",
        "special_conditions": ["OXYGEN_THERAPY"],
        "languages_spoken": ["Spanish", "English"],
        "historical_caregivers": ["cg_005"],
        "preferences": {"gender_preference": "FEMALE"},
    },
    {
        "id": "client_004",
        "name": "David Chen",
        "neighborhood": "Lower East Side",
        "required_care_level": "PCA",
        "special_conditions": ["MOBILITY_ISSUES"],
        "languages_spoken": ["Mandarin", "English"],
        "historical_caregivers": [],
        "preferences": {"gender_preference": "MALE"},
    },
]

HARDCODED_CAREGIVERS = [
    {
        "id": "cg_001",
        "name": "Sarah Jenkins",
        "base_neighborhood": "Upper East Side",
        "transit_mode": "WALKING",
        "certifications": ["PCA_CERTIFIED", "CPR"],
        "languages": ["English"],
        "availability": {
            "monday": ["MORNING", "AFTERNOON"],
            "tuesday": ["MORNING"],
            "wednesday": ["MORNING", "AFTERNOON"],
            "thursday": ["MORNING"],
            "friday": ["MORNING", "AFTERNOON"],
        },
        "rating": 4.8,
        "gender": "FEMALE",
    },
    {
        "id": "cg_002",
        "name": "Rachel Levy",
        "base_neighborhood": "Upper West Side",
        "transit_mode": "SUBWAY",
        "certifications": ["HHA_CERTIFIED", "DEMENTIA_SPECIALIST", "CPR"],
        "languages": ["English", "Yiddish", "Russian"],
        "availability": {
            "monday": ["MORNING", "AFTERNOON"],
            "tuesday": ["MORNING", "AFTERNOON"],
            "wednesday": ["MORNING"],
            "thursday": ["MORNING", "AFTERNOON"],
            "friday": ["MORNING"],
        },
        "rating": 4.9,
        "gender": "FEMALE",
    },
    {
        "id": "cg_003",
        "name": "John Davies",
        "base_neighborhood": "Chelsea",
        "transit_mode": "WALKING",
        "certifications": ["PCA_CERTIFIED"],
        "languages": ["English"],
        "availability": {
            "monday": ["MORNING", "AFTERNOON", "EVENING"],
            "tuesday": ["MORNING"],
            "wednesday": ["AFTERNOON", "EVENING"],
            "thursday": ["MORNING"],
            "friday": ["MORNING", "AFTERNOON"],
        },
        "rating": 4.2,
        "gender": "MALE",
    },
    {
        "id": "cg_004",
        "name": "Elena Rodriguez",
        "base_neighborhood": "Harlem",
        "transit_mode": "SUBWAY",
        "certifications": ["HHA_CERTIFIED", "CPR"],
        "languages": ["Spanish", "English"],
        "availability": {
            "monday": ["MORNING", "AFTERNOON"],
            "tuesday": ["MORNING", "AFTERNOON", "EVENING"],
            "wednesday": ["MORNING"],
            "thursday": ["AFTERNOON"],
            "friday": ["MORNING", "AFTERNOON"],
        },
        "rating": 4.7,
        "gender": "FEMALE",
    },
    {
        "id": "cg_005",
        "name": "Carmen Delgado",
        "base_neighborhood": "Washington Heights",
        "transit_mode": "WALKING",
        "certifications": ["HHA_CERTIFIED", "CPR", "ALZHEIMERS_CARE"],
        "languages": ["Spanish", "English"],
        "availability": {
            "monday": ["MORNING", "AFTERNOON", "EVENING"],
            "tuesday": ["MORNING", "AFTERNOON"],
            "wednesday": ["MORNING", "AFTERNOON"],
            "thursday": ["MORNING"],
            "friday": ["MORNING", "AFTERNOON", "EVENING"],
        },
        "rating": 5.0,
        "gender": "FEMALE",
    },
    {
        "id": "cg_006",
        "name": "Wei Lin",
        "base_neighborhood": "Lower East Side",
        "transit_mode": "WALKING",
        "certifications": ["PCA_CERTIFIED", "CPR"],
        "languages": ["Mandarin", "English"],
        "availability": {
            "monday": ["MORNING", "AFTERNOON"],
            "tuesday": ["MORNING"],
            "wednesday": ["MORNING", "AFTERNOON"],
            "thursday": ["AFTERNOON", "EVENING"],
            "friday": ["MORNING"],
        },
        "rating": 4.6,
        "gender": "MALE",
    },
]


def generate_availability() -> dict:
    """Generate a realistic availability schedule. Always includes Monday MORNING for demo."""
    avail = {}
    for day in DAYS:
        if random.random() < 0.7:  # 70% chance available on any given day
            num_shifts = random.randint(1, 3)
            shifts = random.sample(SHIFTS, num_shifts)
            avail[day] = shifts
    # Ensure Monday MORNING is always available for demo reliability
    if "monday" not in avail:
        avail["monday"] = ["MORNING"]
    elif "MORNING" not in avail["monday"]:
        avail["monday"].append("MORNING")
    return avail


def generate_client(client_id: int) -> dict:
    """Generate a random client record."""
    care_level = random.choice(CARE_LEVELS)
    # Language: always English + maybe one more
    langs = ["English"]
    if random.random() < 0.4:
        extra_lang = random.choice([l for l in LANGUAGES if l != "English"])
        langs.append(extra_lang)

    conditions = []
    if random.random() < 0.5:
        conditions = random.sample(SPECIAL_CONDITIONS, random.randint(1, 2))

    gender_pref = random.choice(["ANY", "ANY", "ANY", "FEMALE", "MALE"])  # Weighted toward ANY

    return {
        "id": f"client_{client_id:03d}",
        "name": fake.name(),
        "neighborhood": random.choice(NEIGHBORHOODS),
        "required_care_level": care_level,
        "special_conditions": conditions,
        "languages_spoken": langs,
        "historical_caregivers": [],
        "preferences": {"gender_preference": gender_pref},
    }


def generate_caregiver(cg_id: int) -> dict:
    """Generate a random caregiver record."""
    # Certification distribution: ~40% HHA, ~50% PCA, ~10% just CPR
    roll = random.random()
    if roll < 0.4:
        base_cert = "HHA"
        certs = ["HHA_CERTIFIED"]
    elif roll < 0.9:
        base_cert = "PCA"
        certs = ["PCA_CERTIFIED"]
    else:
        certs = []

    # Add extra certifications
    if random.random() < 0.6:
        extras = random.sample(EXTRA_CERTS, random.randint(1, 2))
        certs.extend(extras)

    # Deduplicate
    certs = list(set(certs))

    # Languages: always English + maybe extras
    langs = ["English"]
    if random.random() < 0.4:
        extra_lang = random.choice(["Spanish", "Mandarin", "Russian", "Yiddish", "Polish", "Italian"])
        langs.append(extra_lang)
    if random.random() < 0.15:
        another = random.choice([l for l in LANGUAGES if l not in langs])
        langs.append(another)

    gender = random.choice(["MALE", "FEMALE"])

    return {
        "id": f"cg_{cg_id:03d}",
        "name": fake.name(),
        "base_neighborhood": random.choice(NEIGHBORHOODS),
        "transit_mode": random.choice(["SUBWAY", "CAR", "WALKING"]),
        "certifications": certs,
        "languages": langs,
        "availability": generate_availability(),
        "rating": round(random.uniform(3.5, 5.0), 1),
        "gender": gender,
    }


def main():
    # Start with hardcoded personas
    clients = list(HARDCODED_CLIENTS)
    caregivers = list(HARDCODED_CAREGIVERS)

    # Generate remaining clients (IDs 005-020)
    for i in range(5, 21):
        clients.append(generate_client(i))

    # Generate remaining caregivers (IDs 007-050)
    for i in range(7, 51):
        caregivers.append(generate_caregiver(i))

    # Sprinkle some historical_caregiver links into generated clients for variety
    for client in clients[4:]:  # Skip hardcoded ones
        if random.random() < 0.3:
            cg_id = random.choice(caregivers)["id"]
            client["historical_caregivers"] = [cg_id]

    # Ensure every neighborhood has at least 2 caregivers
    neighborhood_counts = {}
    for cg in caregivers:
        n = cg["base_neighborhood"]
        neighborhood_counts[n] = neighborhood_counts.get(n, 0) + 1
    for n in NEIGHBORHOODS:
        while neighborhood_counts.get(n, 0) < 2:
            # Reassign a random generated caregiver from the most populous neighborhood
            most = max(neighborhood_counts, key=neighborhood_counts.get)
            for cg in reversed(caregivers):
                if cg["base_neighborhood"] == most and cg["id"] not in [h["id"] for h in HARDCODED_CAREGIVERS]:
                    cg["base_neighborhood"] = n
                    neighborhood_counts[most] -= 1
                    neighborhood_counts[n] = neighborhood_counts.get(n, 0) + 1
                    break

    # Write output
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    os.makedirs(data_dir, exist_ok=True)

    clients_path = os.path.join(data_dir, "clients.json")
    caregivers_path = os.path.join(data_dir, "caregivers.json")

    with open(clients_path, "w") as f:
        json.dump(clients, f, indent=2)

    with open(caregivers_path, "w") as f:
        json.dump(caregivers, f, indent=2)

    print(f"Generated {len(clients)} clients -> {clients_path}")
    print(f"Generated {len(caregivers)} caregivers -> {caregivers_path}")


if __name__ == "__main__":
    main()
