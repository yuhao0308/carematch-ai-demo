"""In-memory data store for clients, caregivers, and schedule events, loaded from JSON files."""

import json
import os
from typing import Optional

from models.schemas import ElderlyClient, CaregiverEmployee, ScheduleEvent

_DATA_DIR = os.path.join(os.path.dirname(__file__))

_clients: list[ElderlyClient] = []
_caregivers: list[CaregiverEmployee] = []
_events: list[ScheduleEvent] = []


def _load_json(filename: str) -> list[dict]:
    path = os.path.join(_DATA_DIR, filename)
    with open(path) as f:
        return json.load(f)


def reload_data() -> None:
    """Reload all data from disk. Used at startup and for demo reset."""
    global _clients, _caregivers, _events
    _clients = [ElderlyClient(**r) for r in _load_json("clients.json")]
    _caregivers = [CaregiverEmployee(**r) for r in _load_json("caregivers.json")]
    _events = [ScheduleEvent(**r) for r in _load_json("events.json")]


def get_all_clients() -> list[ElderlyClient]:
    return _clients


def get_all_caregivers() -> list[CaregiverEmployee]:
    return _caregivers


def get_client_by_id(client_id: str) -> Optional[ElderlyClient]:
    return next((c for c in _clients if c.id == client_id), None)


def get_caregiver_by_id(caregiver_id: str) -> Optional[CaregiverEmployee]:
    return next((cg for cg in _caregivers if cg.id == caregiver_id), None)


# --- Schedule Events ---

def get_all_events() -> list[ScheduleEvent]:
    return _events


def get_event_by_id(event_id: str) -> Optional[ScheduleEvent]:
    return next((e for e in _events if e.id == event_id), None)


def get_events_by_date_range(start: str, end: str) -> list[ScheduleEvent]:
    """Return events within a date range (inclusive)."""
    return [e for e in _events if start <= e.date <= end]


def assign_caregiver_to_event(event_id: str, caregiver_id: str) -> Optional[ScheduleEvent]:
    """Assign a caregiver to an event in-memory. Returns updated event or None."""
    for i, event in enumerate(_events):
        if event.id == event_id:
            updated = event.model_copy(update={
                "assigned_caregiver_id": caregiver_id,
                "status": "PENDING",
            })
            _events[i] = updated
            return updated
    return None


def confirm_assignment(event_id: str) -> Optional[ScheduleEvent]:
    """Confirm a pending assignment, transitioning status to ASSIGNED."""
    for i, event in enumerate(_events):
        status_val = event.status.value if hasattr(event.status, 'value') else event.status
        if event.id == event_id and status_val == "PENDING":
            updated = event.model_copy(update={"status": "ASSIGNED"})
            _events[i] = updated
            return updated
    return None


def get_assigned_caregiver_ids(date: str, shift: str) -> set[str]:
    """Return set of caregiver IDs already assigned to events on given date+shift."""
    return {
        e.assigned_caregiver_id
        for e in _events
        if e.date == date and e.shift.value == shift and e.assigned_caregiver_id is not None
    }


# Load data on module import
reload_data()
