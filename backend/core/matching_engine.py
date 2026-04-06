"""Two-pass deterministic matching engine for caregiver-client matching."""

from datetime import datetime

from core.config import SCORING_WEIGHTS, EVENT_TYPE_WEIGHTS, get_proximity_factor
from models.schemas import (
    CaregiverEmployee,
    ElderlyClient,
    ScoreBreakdown,
    ScoredCandidate,
    ServiceRequest,
    ScheduleEvent,
    meets_certification_requirement,
)

# Maps special conditions to matching certifications
_CONDITION_TO_CERT = {
    "DEMENTIA": "DEMENTIA_SPECIALIST",
    "ALZHEIMERS": "ALZHEIMERS_CARE",
    "MOBILITY_ISSUES": "HOYER_LIFT_TRAINED",
}


def _get_day_of_week(date_str: str) -> str:
    """Convert ISO date string to lowercase day name."""
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%A").lower()


def _is_available(cg: CaregiverEmployee, day: str, shift: str) -> bool:
    """Check if caregiver is available on the given day and shift."""
    return shift in [s.value for s in cg.availability.get(day, [])]


def _shares_language(cg: CaregiverEmployee, client: ElderlyClient) -> bool:
    """Check if caregiver shares at least one language with client."""
    cg_langs = {lang.value for lang in cg.languages}
    client_langs = {lang.value for lang in client.languages_spoken}
    return bool(cg_langs & client_langs)


def _meets_gender_preference(cg: CaregiverEmployee, client: ElderlyClient) -> bool:
    """Check if caregiver meets client's gender preference."""
    pref = client.preferences.gender_preference.value
    if pref == "ANY":
        return True
    return cg.gender.value == pref


# --- Pass 1: Hard Constraint Filtering ---

def filter_eligible_caregivers(
    service_request: ServiceRequest,
    client: ElderlyClient,
    caregivers: list[CaregiverEmployee],
) -> list[CaregiverEmployee]:
    """Filter caregivers by hard constraints. Returns only eligible candidates."""
    day = _get_day_of_week(service_request.requested_date)
    shift = service_request.requested_shift.value
    eligible = []

    for cg in caregivers:
        # Temporal availability
        if not _is_available(cg, day, shift):
            continue
        # Certification hierarchy
        if not meets_certification_requirement(cg.certifications, service_request.care_level):
            continue
        # Language match
        if not _shares_language(cg, client):
            continue
        # Gender preference
        if not _meets_gender_preference(cg, client):
            continue

        eligible.append(cg)

    return eligible


# --- Pass 2: Weighted Scoring ---

def _calculate_skill_overlap(cg: CaregiverEmployee, client: ElderlyClient) -> int:
    """Count matching special conditions between caregiver certs and client conditions."""
    count = 0
    for condition in client.special_conditions:
        matching_cert = _CONDITION_TO_CERT.get(condition)
        if matching_cert and matching_cert in cg.certifications:
            count += 1
    return count


def score_caregivers(
    client: ElderlyClient,
    eligible: list[CaregiverEmployee],
) -> list[ScoredCandidate]:
    """Score and rank eligible caregivers. Returns top 3 sorted by total_score descending."""
    scored = []

    for cg in eligible:
        # Continuity of Care (35 pts)
        continuity = SCORING_WEIGHTS["CONTINUITY_BONUS"] if cg.id in client.historical_caregivers else 0.0

        # Geographic Proximity (30 pts)
        proximity_factor = get_proximity_factor(cg.base_neighborhood.value, client.neighborhood.value)
        proximity = proximity_factor * SCORING_WEIGHTS["PROXIMITY_MAX"]

        # Skill/Specialty Overlap (20 pts, 10 per match, capped at 20)
        overlap = _calculate_skill_overlap(cg, client)
        skill = min(overlap * 10.0, SCORING_WEIGHTS["SKILL_MATCH_MAX"])

        # Performance Rating (15 pts)
        rating = (cg.rating / 5.0) * SCORING_WEIGHTS["RATING_WEIGHT"]

        total = round(continuity + proximity + skill + rating, 1)

        scored.append(ScoredCandidate(
            caregiver=cg,
            total_score=total,
            breakdown=ScoreBreakdown(
                continuity_score=continuity,
                proximity_score=round(proximity, 1),
                skill_score=skill,
                rating_score=round(rating, 1),
            ),
        ))

    # Sort descending by total_score, then by rating as tiebreaker
    scored.sort(key=lambda x: (x.total_score, x.caregiver.rating), reverse=True)
    return scored[:3]


# --- Pipeline ---

def generate_matches(
    service_request: ServiceRequest,
    client: ElderlyClient,
    all_caregivers: list[CaregiverEmployee],
) -> list[ScoredCandidate]:
    """Full matching pipeline: Pass 1 (filter) + Pass 2 (score). Returns top 3."""
    eligible = filter_eligible_caregivers(service_request, client, all_caregivers)
    if not eligible:
        return []
    return score_caregivers(client, eligible)


# --- Event-Aware Matching ---

def _count_shared_languages(cg: CaregiverEmployee, client: ElderlyClient) -> int:
    """Count number of shared languages between caregiver and client."""
    cg_langs = {lang.value for lang in cg.languages}
    client_langs = {lang.value for lang in client.languages_spoken}
    return len(cg_langs & client_langs)


def _compute_context_bonus(
    cg: CaregiverEmployee,
    client: ElderlyClient,
    event_type: str,
    max_bonus: float,
) -> float:
    """Compute event-type-specific context bonus."""
    if max_bonus == 0:
        return 0.0

    if event_type in ("WELLNESS_CALL",):
        # Language depth: more shared languages = higher bonus
        shared = _count_shared_languages(cg, client)
        total_client_langs = len(client.languages_spoken)
        if total_client_langs == 0:
            return 0.0
        return (shared / total_client_langs) * max_bonus

    if event_type in ("TRANSPORTATION", "CRUISE_TRANSPORT"):
        # CAR transit mode is strongly preferred
        score = 0.0
        if cg.transit_mode.value == "CAR":
            score += max_bonus * 0.7
        elif cg.transit_mode.value == "SUBWAY":
            score += max_bonus * 0.2
        # Rating bonus for reliability
        score += (cg.rating / 5.0) * max_bonus * 0.3
        return min(score, max_bonus)

    if event_type in ("PHYSICAL_THERAPY", "MEDICAL_EXAM"):
        # Bonus for extra relevant certifications beyond minimum
        extra_certs = set(cg.certifications) - {"PCA_CERTIFIED", "HHA_CERTIFIED"}
        relevant = {"CPR", "DEMENTIA_SPECIALIST", "HOYER_LIFT_TRAINED", "ALZHEIMERS_CARE"}
        count = len(extra_certs & relevant)
        return min((count / 2) * max_bonus, max_bonus)

    if event_type in ("OUTING", "HOLIDAY_EVENT"):
        # Familiarity + high rating
        score = 0.0
        if cg.id in client.historical_caregivers:
            score += max_bonus * 0.5
        score += (cg.rating / 5.0) * max_bonus * 0.5
        return min(score, max_bonus)

    return 0.0


def score_caregivers_for_event(
    client: ElderlyClient,
    eligible: list[CaregiverEmployee],
    event_type: str,
) -> list[ScoredCandidate]:
    """Score and rank eligible caregivers using event-type-aware weights. Returns top 3."""
    weights = EVENT_TYPE_WEIGHTS.get(event_type, SCORING_WEIGHTS)
    scored = []

    for cg in eligible:
        continuity = weights["CONTINUITY_BONUS"] if cg.id in client.historical_caregivers else 0.0

        proximity_factor = get_proximity_factor(cg.base_neighborhood.value, client.neighborhood.value)
        proximity = proximity_factor * weights["PROXIMITY_MAX"]

        overlap = _calculate_skill_overlap(cg, client)
        skill = min(overlap * 10.0, weights["SKILL_MATCH_MAX"])

        rating = (cg.rating / 5.0) * weights["RATING_WEIGHT"]

        context = _compute_context_bonus(cg, client, event_type, weights.get("CONTEXT_BONUS", 0.0))

        total = round(continuity + proximity + skill + rating + context, 1)

        scored.append(ScoredCandidate(
            caregiver=cg,
            total_score=total,
            breakdown=ScoreBreakdown(
                continuity_score=continuity,
                proximity_score=round(proximity, 1),
                skill_score=skill,
                rating_score=round(rating + context, 1),  # fold context into rating for display
            ),
        ))

    scored.sort(key=lambda x: (x.total_score, x.caregiver.rating), reverse=True)
    return scored[:3]


def generate_event_matches(
    event: ScheduleEvent,
    client: ElderlyClient,
    all_caregivers: list[CaregiverEmployee],
    assigned_ids: set[str],
) -> tuple[list[ScoredCandidate], bool]:
    """Event-aware matching pipeline. Returns (top 3 matches, all_occupied flag)."""
    service_request = ServiceRequest(
        request_id=f"evt_{event.id}",
        client_id=client.id,
        requested_date=event.date,
        requested_shift=event.shift,
        care_level=event.care_level,
    )
    eligible = filter_eligible_caregivers(service_request, client, all_caregivers)

    # Filter out caregivers already assigned to other events on same date+shift
    available = [cg for cg in eligible if cg.id not in assigned_ids]

    all_occupied = len(available) == 0 and len(eligible) > 0

    if not available:
        # If all occupied, still show the eligible ones but flag it
        if eligible:
            return score_caregivers_for_event(client, eligible[:5], event.event_type.value), True
        return [], True

    return score_caregivers_for_event(client, available, event.event_type.value), all_occupied
