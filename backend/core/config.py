SCORING_WEIGHTS = {
    "CONTINUITY_BONUS": 35.0,
    "PROXIMITY_MAX": 30.0,
    "SKILL_MATCH_MAX": 20.0,
    "RATING_WEIGHT": 15.0,
}

HARD_CONSTRAINTS = {
    "REQUIRE_LANGUAGE_MATCH": True,
    "REQUIRE_CERTIFICATION_HIERARCHY": True,
}

# Event-type-aware scoring weights.
# Each profile sums to 100 (continuity + proximity + skill + rating + context_bonus).
EVENT_TYPE_WEIGHTS = {
    "WELLNESS_CALL": {
        "CONTINUITY_BONUS": 20.0,
        "PROXIMITY_MAX": 10.0,
        "SKILL_MATCH_MAX": 10.0,
        "RATING_WEIGHT": 10.0,
        "CONTEXT_BONUS": 50.0,
    },
    "TRANSPORTATION": {
        "CONTINUITY_BONUS": 15.0,
        "PROXIMITY_MAX": 25.0,
        "SKILL_MATCH_MAX": 15.0,
        "RATING_WEIGHT": 10.0,
        "CONTEXT_BONUS": 35.0,
    },
    "OUTING": {
        "CONTINUITY_BONUS": 25.0,
        "PROXIMITY_MAX": 20.0,
        "SKILL_MATCH_MAX": 10.0,
        "RATING_WEIGHT": 15.0,
        "CONTEXT_BONUS": 30.0,
    },
    "PHYSICAL_THERAPY": {
        "CONTINUITY_BONUS": 15.0,
        "PROXIMITY_MAX": 20.0,
        "SKILL_MATCH_MAX": 30.0,
        "RATING_WEIGHT": 15.0,
        "CONTEXT_BONUS": 20.0,
    },
    "MEDICAL_EXAM": {
        "CONTINUITY_BONUS": 10.0,
        "PROXIMITY_MAX": 20.0,
        "SKILL_MATCH_MAX": 35.0,
        "RATING_WEIGHT": 15.0,
        "CONTEXT_BONUS": 20.0,
    },
    "CRUISE_TRANSPORT": {
        "CONTINUITY_BONUS": 10.0,
        "PROXIMITY_MAX": 15.0,
        "SKILL_MATCH_MAX": 15.0,
        "RATING_WEIGHT": 10.0,
        "CONTEXT_BONUS": 50.0,
    },
    "HOLIDAY_EVENT": {
        "CONTINUITY_BONUS": 25.0,
        "PROXIMITY_MAX": 15.0,
        "SKILL_MATCH_MAX": 10.0,
        "RATING_WEIGHT": 15.0,
        "CONTEXT_BONUS": 35.0,
    },
    "GENERAL_VISIT": {
        "CONTINUITY_BONUS": 35.0,
        "PROXIMITY_MAX": 30.0,
        "SKILL_MATCH_MAX": 20.0,
        "RATING_WEIGHT": 15.0,
        "CONTEXT_BONUS": 0.0,
    },
}

# Manhattan neighborhood adjacency matrix.
# Values represent proximity factor (1.0 = same, 0.0 = unreachable).
# Geographically: Washington Heights is north, Lower East Side is south.
# Layout roughly: WH (north) -> Harlem -> UWS/UES (central) -> Chelsea/GV (mid) -> LES (south)
_NEIGHBORHOODS = [
    "Upper West Side",
    "Upper East Side",
    "Harlem",
    "Chelsea",
    "Lower East Side",
    "Greenwich Village",
    "Washington Heights",
]

NEIGHBORHOOD_ADJACENCY: dict[str, dict[str, float]] = {
    "Upper West Side": {
        "Upper West Side": 1.0,
        "Upper East Side": 0.7,
        "Harlem": 0.7,
        "Chelsea": 0.5,
        "Lower East Side": 0.2,
        "Greenwich Village": 0.4,
        "Washington Heights": 0.5,
    },
    "Upper East Side": {
        "Upper West Side": 0.7,
        "Upper East Side": 1.0,
        "Harlem": 0.6,
        "Chelsea": 0.4,
        "Lower East Side": 0.3,
        "Greenwich Village": 0.4,
        "Washington Heights": 0.4,
    },
    "Harlem": {
        "Upper West Side": 0.7,
        "Upper East Side": 0.6,
        "Harlem": 1.0,
        "Chelsea": 0.3,
        "Lower East Side": 0.2,
        "Greenwich Village": 0.3,
        "Washington Heights": 0.7,
    },
    "Chelsea": {
        "Upper West Side": 0.5,
        "Upper East Side": 0.4,
        "Harlem": 0.3,
        "Chelsea": 1.0,
        "Lower East Side": 0.5,
        "Greenwich Village": 0.8,
        "Washington Heights": 0.2,
    },
    "Lower East Side": {
        "Upper West Side": 0.2,
        "Upper East Side": 0.3,
        "Harlem": 0.2,
        "Chelsea": 0.5,
        "Lower East Side": 1.0,
        "Greenwich Village": 0.7,
        "Washington Heights": 0.15,
    },
    "Greenwich Village": {
        "Upper West Side": 0.4,
        "Upper East Side": 0.4,
        "Harlem": 0.3,
        "Chelsea": 0.8,
        "Lower East Side": 0.7,
        "Greenwich Village": 1.0,
        "Washington Heights": 0.2,
    },
    "Washington Heights": {
        "Upper West Side": 0.5,
        "Upper East Side": 0.4,
        "Harlem": 0.7,
        "Chelsea": 0.2,
        "Lower East Side": 0.15,
        "Greenwich Village": 0.2,
        "Washington Heights": 1.0,
    },
}


def get_proximity_factor(neighborhood_a: str, neighborhood_b: str) -> float:
    """Return proximity factor between two neighborhoods (0.0 to 1.0)."""
    return NEIGHBORHOOD_ADJACENCY.get(neighborhood_a, {}).get(neighborhood_b, 0.0)
