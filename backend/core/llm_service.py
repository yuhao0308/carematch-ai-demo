"""LLM orchestration layer: prompt construction, API calls, and fallback handling."""

import asyncio
import json
import logging
import os
from typing import Optional

import ollama

logger = logging.getLogger(__name__)

from models.schemas import ElderlyClient, ScoredCandidate, ScheduleEvent

_SYSTEM_PROMPT = """You are an expert Caregiver Dispatch Coordinator AI operating in New York State.
Your primary objective is to explain why a specific caregiver was algorithmically matched with an elderly client.
You will be provided with the Client's profile JSON, the Caregiver's profile JSON, and the Algorithmic Score Breakdown JSON.

STRICT GUARDRAILS AND RULES:
1. Explain the match in exactly 3 to 4 professional, empathetic sentences.
2. Highlight the most mathematically significant factors from the score breakdown (e.g., continuity of care, geographic proximity, medical certifications, or linguistic matches).
3. ABSOLUTELY DO NOT invent, assume, or hallucinate any skills, locations, transit modes, or personality traits that are not explicitly present in the provided JSON payload.
4. Keep the tone reassuring, maintaining a focus on the safety and well-being of the elderly client.
5. If the caregiver has previously worked with the client (indicated by the continuity score being > 0), you MUST mention this as a primary benefit, as continuity of care is a vital standard.

EXAMPLE INPUT:
Client: Requires HHA, Dementia care, Upper West Side.
Caregiver: Rachel Levy. HHA Certified, Dementia Specialist, Upper West Side. Continuity Score: 35.

EXAMPLE OUTPUT:
I strongly recommend Rachel Levy as the optimal match for this request. Because Rachel has successfully provided care for the client in the past, her assignment ensures vital continuity of care, which is a critical standard for dementia patients. Furthermore, Rachel holds the required HHA and Dementia care certifications and is located in the same neighborhood, ensuring a highly reliable and compliant schedule fit."""

LLM_TIMEOUT_SECONDS = 30.0
QUERY_TIMEOUT_SECONDS = 30.0

FALLBACK_TEMPLATE = (
    "Recommended based on an algorithmic match of {score}% considering "
    "geographic proximity, medical certification compliance, and scheduling availability."
)

_QUERY_FALLBACK = (
    "I'm unable to provide additional details at this time. "
    "The match was determined by algorithmic scoring of proximity, "
    "certifications, and care history."
)


def _build_user_message(client: ElderlyClient, candidate: ScoredCandidate) -> str:
    """Construct the user message with client, caregiver, and score data."""
    client_data = {
        "name": client.name,
        "neighborhood": client.neighborhood.value,
        "required_care_level": client.required_care_level.value,
        "special_conditions": client.special_conditions,
        "languages_spoken": [l.value for l in client.languages_spoken],
        "historical_caregivers": client.historical_caregivers,
        "gender_preference": client.preferences.gender_preference.value,
    }
    cg = candidate.caregiver
    caregiver_data = {
        "name": cg.name,
        "base_neighborhood": cg.base_neighborhood.value,
        "certifications": cg.certifications,
        "languages": [l.value for l in cg.languages],
        "rating": cg.rating,
        "transit_mode": cg.transit_mode.value,
    }
    breakdown_data = {
        "total_score": candidate.total_score,
        "continuity_score": candidate.breakdown.continuity_score,
        "proximity_score": candidate.breakdown.proximity_score,
        "skill_score": candidate.breakdown.skill_score,
        "rating_score": candidate.breakdown.rating_score,
    }
    return (
        f"Client Profile:\n{json.dumps(client_data, indent=2)}\n\n"
        f"Matched Caregiver:\n{json.dumps(caregiver_data, indent=2)}\n\n"
        f"Algorithmic Score Breakdown:\n{json.dumps(breakdown_data, indent=2)}"
    )


def get_fallback_explanation(score: float) -> str:
    """Return a fallback explanation when LLM is unavailable."""
    return FALLBACK_TEMPLATE.format(score=round(score))


async def _call_ollama(
    contents: str,
    system_instruction: str,
    timeout: float,
) -> Optional[str]:
    """Call local Ollama LLM. Returns None on failure."""
    model = os.environ.get("LLM_MODEL", "llama3.1:8b")

    try:
        _host = os.environ.get("OLLAMA_HOST")
        client = ollama.AsyncClient(host=_host) if _host else ollama.AsyncClient()
        response = await asyncio.wait_for(
            client.chat(
                model=model,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": contents},
                ],
            ),
            timeout=timeout,
        )
        return response.message.content
    except (asyncio.TimeoutError, Exception) as e:
        logger.error("LLM call failed: %s: %s", type(e).__name__, e)
        return None


async def generate_explanation(
    client: ElderlyClient, candidate: ScoredCandidate
) -> str:
    """Generate LLM explanation for a match. Returns fallback on failure/timeout."""
    user_message = _build_user_message(client, candidate)
    result = await _call_ollama(
        contents=user_message,
        system_instruction=_SYSTEM_PROMPT,
        timeout=LLM_TIMEOUT_SECONDS,
    )
    return result or get_fallback_explanation(candidate.total_score)


_EVENT_SYSTEM_PROMPT = """You are an expert Caregiver Dispatch Coordinator AI operating in New York State.
Your objective is to explain why a specific caregiver is recommended for a particular care EVENT.
You will be provided with the Event details, Client profile, Caregiver profile, and Score Breakdown.

STRICT GUARDRAILS AND RULES:
1. Explain the recommendation in exactly 2 to 3 professional, empathetic sentences.
2. Your explanation MUST be tailored to the EVENT TYPE:
   - WELLNESS_CALL: Emphasize language fluency, communication ability, and reliability for phone check-ins.
   - TRANSPORTATION/CRUISE_TRANSPORT: Emphasize transit mode (especially if they drive), route reliability, and punctuality.
   - PHYSICAL_THERAPY/MEDICAL_EXAM: Emphasize medical certifications, specialized training, and clinical experience.
   - OUTING/HOLIDAY_EVENT: Emphasize rapport, familiarity with the client, patience, and interpersonal warmth.
   - GENERAL_VISIT: Emphasize overall match quality, continuity of care, and proximity.
3. ABSOLUTELY DO NOT invent, assume, or hallucinate any skills, locations, or traits not in the provided JSON.
4. If the caregiver has previously worked with the client (continuity score > 0), MUST mention this.
5. Keep the tone reassuring, focusing on safety and well-being."""


def _build_event_user_message(
    client: ElderlyClient, candidate: ScoredCandidate, event: ScheduleEvent
) -> str:
    """Construct user message with event, client, caregiver, and score data."""
    event_data = {
        "title": event.title,
        "event_type": event.event_type.value,
        "date": event.date,
        "shift": event.shift.value,
        "care_level": event.care_level.value,
        "notes": event.notes,
    }
    client_data = {
        "name": client.name,
        "neighborhood": client.neighborhood.value,
        "required_care_level": client.required_care_level.value,
        "special_conditions": client.special_conditions,
        "languages_spoken": [l.value for l in client.languages_spoken],
        "historical_caregivers": client.historical_caregivers,
        "gender_preference": client.preferences.gender_preference.value,
    }
    cg = candidate.caregiver
    caregiver_data = {
        "name": cg.name,
        "base_neighborhood": cg.base_neighborhood.value,
        "certifications": cg.certifications,
        "languages": [l.value for l in cg.languages],
        "rating": cg.rating,
        "transit_mode": cg.transit_mode.value,
    }
    breakdown_data = {
        "total_score": candidate.total_score,
        "continuity_score": candidate.breakdown.continuity_score,
        "proximity_score": candidate.breakdown.proximity_score,
        "skill_score": candidate.breakdown.skill_score,
        "rating_score": candidate.breakdown.rating_score,
    }
    return (
        f"Event Details:\n{json.dumps(event_data, indent=2)}\n\n"
        f"Client Profile:\n{json.dumps(client_data, indent=2)}\n\n"
        f"Matched Caregiver:\n{json.dumps(caregiver_data, indent=2)}\n\n"
        f"Algorithmic Score Breakdown:\n{json.dumps(breakdown_data, indent=2)}"
    )


async def generate_event_explanation(
    client: ElderlyClient, candidate: ScoredCandidate, event: ScheduleEvent
) -> str:
    """Generate LLM explanation for an event-based match. Returns fallback on failure."""
    user_message = _build_event_user_message(client, candidate, event)
    result = await _call_ollama(
        contents=user_message,
        system_instruction=_EVENT_SYSTEM_PROMPT,
        timeout=LLM_TIMEOUT_SECONDS,
    )
    return result or get_fallback_explanation(candidate.total_score)


async def generate_query_response(
    context: dict, question: str
) -> str:
    """Answer a follow-up question about a match using cached context."""
    context_str = json.dumps(context, indent=2, default=str)
    system = (
        f"{_SYSTEM_PROMPT}\n\n"
        "You are now answering a follow-up question about a previous match. "
        "Use the match context below to answer accurately. "
        "Do not invent information not present in the context.\n\n"
        f"Match Context:\n{context_str}"
    )
    result = await _call_ollama(
        contents=question,
        system_instruction=system,
        timeout=QUERY_TIMEOUT_SECONDS,
    )
    return result or _QUERY_FALLBACK
