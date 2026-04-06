#!/usr/bin/env python3
"""End-to-end evaluation script for CareMatch AI demo acceptance criteria."""

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from data.store import get_all_clients, get_all_caregivers, get_client_by_id
from core.matching_engine import generate_matches
from models.schemas import ServiceRequest, CareLevel

PASS = "\033[92mPASS\033[0m"
FAIL = "\033[91mFAIL\033[0m"


def make_request(client_id, date, shift, care_level):
    return ServiceRequest(
        request_id="eval", client_id=client_id,
        requested_date=date, requested_shift=shift, care_level=care_level,
    )


def scenario_1_proximity_trap():
    """HHA MORNING for client_001: cg_001 absent, cg_002 in top 3."""
    client = get_client_by_id("client_001")
    req = make_request("client_001", "2026-04-06", "MORNING", "HHA")
    matches = generate_matches(req, client, get_all_caregivers())
    ids = [m.caregiver.id for m in matches]
    ok = "cg_001" not in ids and "cg_002" in ids
    return ok, f"match_ids={ids}"


def scenario_2_continuity_override():
    """HHA MORNING for client_003: cg_005 is #1, continuity = 35."""
    client = get_client_by_id("client_003")
    req = make_request("client_003", "2026-04-06", "MORNING", "HHA")
    matches = generate_matches(req, client, get_all_caregivers())
    if not matches:
        return False, "No matches returned"
    ok = matches[0].caregiver.id == "cg_005" and matches[0].breakdown.continuity_score == 35.0
    return ok, f"#1={matches[0].caregiver.id}, continuity={matches[0].breakdown.continuity_score}"


def scenario_3_no_pca_in_hha():
    """No PCA-only caregiver appears in any HHA result."""
    all_cg = get_all_caregivers()
    failures = []
    for client in get_all_clients():
        if client.required_care_level != CareLevel.HHA:
            continue
        req = make_request(client.id, "2026-04-06", "MORNING", "HHA")
        matches = generate_matches(req, client, all_cg)
        for m in matches:
            if "HHA_CERTIFIED" not in m.caregiver.certifications:
                failures.append(f"{client.id} matched {m.caregiver.id} (no HHA)")
    ok = len(failures) == 0
    return ok, f"violations={failures}" if failures else "clean"


def scenario_4_language_constraint():
    """No caregiver without shared language in any result."""
    all_cg = get_all_caregivers()
    failures = []
    for client in get_all_clients():
        req = make_request(client.id, "2026-04-06", "MORNING", client.required_care_level.value)
        matches = generate_matches(req, client, all_cg)
        client_langs = {l.value for l in client.languages_spoken}
        for m in matches:
            cg_langs = {l.value for l in m.caregiver.languages}
            if not (client_langs & cg_langs):
                failures.append(f"{client.id} matched {m.caregiver.id} (no shared lang)")
    ok = len(failures) == 0
    return ok, f"violations={failures}" if failures else "clean"


def scenario_5_latency():
    """Average of 5 matching calls < 100ms (engine only, no LLM)."""
    client = get_client_by_id("client_001")
    req = make_request("client_001", "2026-04-06", "MORNING", "HHA")
    all_cg = get_all_caregivers()
    times = []
    for _ in range(5):
        start = time.perf_counter()
        generate_matches(req, client, all_cg)
        elapsed = (time.perf_counter() - start) * 1000
        times.append(elapsed)
    avg = sum(times) / len(times)
    ok = avg < 100  # Engine-only should be well under 100ms
    return ok, f"avg={avg:.1f}ms"


def scenario_6_fallback_explanations():
    """Without API key, engine still works (tested via API test suite)."""
    # This verifies the matching engine works independently of the LLM
    client = get_client_by_id("client_002")
    req = make_request("client_002", "2026-04-06", "MORNING", "PCA")
    matches = generate_matches(req, client, get_all_caregivers())
    ok = len(matches) > 0 and all(m.total_score > 0 for m in matches)
    return ok, f"{len(matches)} matches, all scored"


def main():
    scenarios = [
        ("1. Proximity Trap", scenario_1_proximity_trap),
        ("2. Continuity Override", scenario_2_continuity_override),
        ("3. No PCA in HHA Results", scenario_3_no_pca_in_hha),
        ("4. Language Constraint", scenario_4_language_constraint),
        ("5. Engine Latency <100ms", scenario_5_latency),
        ("6. Engine Works Without LLM", scenario_6_fallback_explanations),
    ]

    print("=" * 60)
    print("CareMatch AI — Demo Evaluation Report")
    print("=" * 60)

    results = []
    for name, fn in scenarios:
        ok, detail = fn()
        status = PASS if ok else FAIL
        print(f"  [{status}] {name}: {detail}")
        results.append(ok)

    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"  Result: {passed}/{total} scenarios passed")
    if passed == total:
        print("  Status: ALL PASS — Demo ready!")
    else:
        print("  Status: FAILURES DETECTED — Fix before demo")
    print("=" * 60)

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
