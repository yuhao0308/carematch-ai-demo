"""API endpoint definitions for CareMatch AI."""

import asyncio
import time
import uuid
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from core.llm_service import generate_explanation, generate_event_explanation, generate_query_response
from core.matching_engine import generate_matches, generate_event_matches
from data.store import (
    assign_caregiver_to_event,
    confirm_assignment,
    get_all_caregivers,
    get_all_clients,
    get_all_events,
    get_assigned_caregiver_ids,
    get_client_by_id,
    get_event_by_id,
    get_events_by_date_range,
    reload_data,
)
from models.schemas import (
    AssignRequest,
    ConfirmRequest,
    EventRecommendationRequest,
    EventRecommendationResponse,
    MatchRequest,
    MatchResponse,
    MatchResult,
    QueryRequest,
    QueryResponse,
    ServiceRequest,
)

router = APIRouter(prefix="/api/v1")

# In-memory cache for match context (for follow-up queries)
_match_contexts: dict[str, dict] = {}


@router.get("/data/seed")
async def get_seed_data():
    """Return all clients, caregivers, and events for frontend hydration."""
    clients = get_all_clients()
    caregivers = get_all_caregivers()
    events = get_all_events()
    return {
        "clients": [c.model_dump() for c in clients],
        "caregivers": [cg.model_dump() for cg in caregivers],
        "events": [e.model_dump() for e in events],
    }


@router.post("/match/generate", response_model=MatchResponse)
async def generate_match(request: MatchRequest):
    """Trigger matching engine + LLM explanation pipeline."""
    start = time.perf_counter()

    client = get_client_by_id(request.client_id)
    if not client:
        raise HTTPException(status_code=404, detail=f"Client {request.client_id} not found")

    service_request = ServiceRequest(
        request_id=f"req_{uuid.uuid4().hex[:8]}",
        client_id=request.client_id,
        requested_date=request.requested_date,
        requested_shift=request.requested_shift,
        care_level=request.care_level,
    )

    scored = generate_matches(service_request, client, get_all_caregivers())

    # Generate LLM explanations concurrently for all matches (Ollama local, no rate limits)
    explanations = await asyncio.gather(
        *[generate_explanation(client, candidate) for candidate in scored]
    )

    results = []
    for candidate, explanation in zip(scored, explanations):
        results.append(MatchResult(
            caregiver=candidate.caregiver,
            score=candidate.total_score,
            breakdown=candidate.breakdown,
            explanation=explanation,
        ))

    elapsed_ms = int((time.perf_counter() - start) * 1000)

    # Cache context for follow-up queries
    context_id = uuid.uuid4().hex[:12]
    _match_contexts[context_id] = {
        "client": client.model_dump(),
        "request": service_request.model_dump(),
        "matches": [r.model_dump() for r in results],
    }

    return MatchResponse(
        status="success",
        processing_time_ms=elapsed_ms,
        context_id=context_id,
        matches=results,
    )


@router.post("/match/query", response_model=QueryResponse)
async def query_match(request: QueryRequest):
    """Answer a follow-up question about a previous match."""
    context = _match_contexts.get(request.match_context_id)
    if not context:
        raise HTTPException(
            status_code=404,
            detail=f"Match context {request.match_context_id} not found",
        )

    answer = await generate_query_response(context, request.question)
    return QueryResponse(status="success", answer=answer)


@router.post("/admin/reset")
async def reset_data():
    """Reload pristine JSON data for demo reset."""
    reload_data()
    _match_contexts.clear()
    return {"status": "reset_complete"}


# --- Schedule Endpoints ---

@router.get("/schedule/events")
async def get_schedule_events(
    start: Optional[str] = Query(None),
    end: Optional[str] = Query(None),
):
    """Return schedule events, optionally filtered by date range."""
    if start and end:
        events = get_events_by_date_range(start, end)
    else:
        events = get_all_events()
    return {"events": [e.model_dump() for e in events]}


@router.post("/schedule/recommend", response_model=EventRecommendationResponse)
async def recommend_for_event(request: EventRecommendationRequest):
    """Run event-aware matching for a specific event."""
    start = time.perf_counter()

    event = get_event_by_id(request.event_id)
    if not event:
        raise HTTPException(status_code=404, detail=f"Event {request.event_id} not found")

    # Use the first client_id for matching (primary client)
    client_id = event.client_ids[0] if event.client_ids else None
    if not client_id:
        raise HTTPException(status_code=400, detail="Event has no associated clients")

    client = get_client_by_id(client_id)
    if not client:
        raise HTTPException(status_code=404, detail=f"Client {client_id} not found")

    # Get caregivers already assigned on this date+shift
    assigned_ids = get_assigned_caregiver_ids(event.date, event.shift.value)

    scored, all_occupied = generate_event_matches(
        event, client, get_all_caregivers(), assigned_ids
    )

    # Generate LLM explanations concurrently
    explanations = await asyncio.gather(
        *[generate_event_explanation(client, candidate, event) for candidate in scored]
    )

    results = []
    for candidate, explanation in zip(scored, explanations):
        results.append(MatchResult(
            caregiver=candidate.caregiver,
            score=candidate.total_score,
            breakdown=candidate.breakdown,
            explanation=explanation,
        ))

    return EventRecommendationResponse(
        event=event,
        recommendations=results,
        all_occupied=all_occupied,
    )


@router.post("/schedule/assign")
async def assign_event(request: AssignRequest):
    """Assign a caregiver to an event."""
    event = get_event_by_id(request.event_id)
    if not event:
        raise HTTPException(status_code=404, detail=f"Event {request.event_id} not found")

    updated = assign_caregiver_to_event(request.event_id, request.caregiver_id)
    if not updated:
        raise HTTPException(status_code=500, detail="Failed to assign caregiver")

    return {"status": "pending", "event": updated.model_dump()}


@router.post("/schedule/confirm")
async def confirm_event(request: ConfirmRequest):
    """Confirm a pending assignment, transitioning to ASSIGNED."""
    event = get_event_by_id(request.event_id)
    if not event:
        raise HTTPException(status_code=404, detail=f"Event {request.event_id} not found")

    status_val = event.status.value if hasattr(event.status, 'value') else event.status
    if status_val != "PENDING":
        raise HTTPException(status_code=400, detail="Event is not in PENDING status")

    updated = confirm_assignment(request.event_id)
    if not updated:
        raise HTTPException(status_code=500, detail="Failed to confirm assignment")

    return {"status": "confirmed", "event": updated.model_dump()}
