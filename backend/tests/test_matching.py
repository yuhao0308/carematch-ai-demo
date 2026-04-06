"""Tests for the matching engine: hard constraints (2.1), scoring (2.2), and pipeline (2.3)."""

import pytest
from data.store import get_all_caregivers, get_client_by_id, get_caregiver_by_id
from core.matching_engine import (
    filter_eligible_caregivers,
    score_caregivers,
    generate_matches,
)
from models.schemas import ServiceRequest


def _make_request(client_id: str, date: str, shift: str, care_level: str) -> ServiceRequest:
    return ServiceRequest(
        request_id="test_req",
        client_id=client_id,
        requested_date=date,
        requested_shift=shift,
        care_level=care_level,
    )


class TestPass1HardConstraints:
    """Ticket 2.1: Hard constraint filtering."""

    def test_proximity_trap_cg001_filtered_out(self):
        """cg_001 (Sarah Jenkins, PCA only) must be filtered for client_001's HHA request."""
        client = get_client_by_id("client_001")
        # 2026-04-06 is a Monday
        req = _make_request("client_001", "2026-04-06", "MORNING", "HHA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        eligible_ids = [cg.id for cg in eligible]
        assert "cg_001" not in eligible_ids

    def test_cg002_passes_all_filters(self):
        """cg_002 (Rachel Levy, HHA + Yiddish) must pass for client_001."""
        client = get_client_by_id("client_001")
        req = _make_request("client_001", "2026-04-06", "MORNING", "HHA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        eligible_ids = [cg.id for cg in eligible]
        assert "cg_002" in eligible_ids

    def test_unavailable_caregiver_filtered(self):
        """A caregiver not available on the requested day/shift is filtered out."""
        client = get_client_by_id("client_002")
        # Request OVERNIGHT on Monday — most caregivers don't have this
        req = _make_request("client_002", "2026-04-06", "OVERNIGHT", "PCA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        # cg_003 (John Davies, Chelsea, PCA) doesn't have OVERNIGHT on Monday
        eligible_ids = [cg.id for cg in eligible]
        assert "cg_003" not in eligible_ids

    def test_no_shared_language_filtered(self):
        """Caregiver with no shared language is filtered out."""
        client = get_client_by_id("client_004")  # Mandarin + English
        req = _make_request("client_004", "2026-04-06", "MORNING", "PCA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        for cg in eligible:
            cg_langs = {l.value for l in cg.languages}
            client_langs = {l.value for l in client.languages_spoken}
            assert cg_langs & client_langs, f"{cg.id} has no shared language"

    def test_gender_preference_filtered(self):
        """Client with MALE preference should not get FEMALE caregivers."""
        client = get_client_by_id("client_004")  # gender_preference: MALE
        req = _make_request("client_004", "2026-04-06", "MORNING", "PCA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        for cg in eligible:
            assert cg.gender.value == "MALE", f"{cg.id} is {cg.gender.value}, expected MALE"


class TestPass2Scoring:
    """Ticket 2.2: Weighted scoring algorithm."""

    def test_continuity_override_cg005_ranks_first(self):
        """cg_005 (Carmen Delgado) must rank #1 for client_003 due to +35 continuity."""
        client = get_client_by_id("client_003")
        req = _make_request("client_003", "2026-04-06", "MORNING", "HHA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        scored = score_caregivers(client, eligible)
        assert len(scored) > 0
        assert scored[0].caregiver.id == "cg_005"
        assert scored[0].breakdown.continuity_score == 35.0

    def test_score_breakdown_math(self):
        """Verify score components are mathematically correct for cg_005 / client_003."""
        client = get_client_by_id("client_003")
        req = _make_request("client_003", "2026-04-06", "MORNING", "HHA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        scored = score_caregivers(client, eligible)
        cg005_result = next(s for s in scored if s.caregiver.id == "cg_005")

        # Continuity: 35 (cg_005 in historical_caregivers)
        assert cg005_result.breakdown.continuity_score == 35.0
        # Proximity: Washington Heights -> Washington Heights = 1.0 * 30 = 30.0
        assert cg005_result.breakdown.proximity_score == 30.0
        # Rating: 5.0/5.0 * 15 = 15.0
        assert cg005_result.breakdown.rating_score == 15.0
        # Total should be sum of all components
        expected_total = (
            cg005_result.breakdown.continuity_score
            + cg005_result.breakdown.proximity_score
            + cg005_result.breakdown.skill_score
            + cg005_result.breakdown.rating_score
        )
        assert cg005_result.total_score == round(expected_total, 1)

    def test_returns_max_3_candidates(self):
        """Scoring always returns at most 3 candidates."""
        client = get_client_by_id("client_002")  # PCA, English, ANY gender — many eligible
        req = _make_request("client_002", "2026-04-06", "MORNING", "PCA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        assert len(eligible) > 3  # Should have many eligible
        scored = score_caregivers(client, eligible)
        assert len(scored) <= 3

    def test_scores_sorted_descending(self):
        """Results must be sorted by total_score descending."""
        client = get_client_by_id("client_002")
        req = _make_request("client_002", "2026-04-06", "MORNING", "PCA")
        eligible = filter_eligible_caregivers(req, client, get_all_caregivers())
        scored = score_caregivers(client, eligible)
        for i in range(len(scored) - 1):
            assert scored[i].total_score >= scored[i + 1].total_score


class TestGenerateMatches:
    """Ticket 2.3: End-to-end pipeline integration tests."""

    def test_proximity_trap_full_pipeline(self):
        """HHA MORNING for client_001: cg_001 absent, cg_002 in top 3."""
        client = get_client_by_id("client_001")
        req = _make_request("client_001", "2026-04-06", "MORNING", "HHA")
        matches = generate_matches(req, client, get_all_caregivers())
        match_ids = [m.caregiver.id for m in matches]
        assert "cg_001" not in match_ids, "Proximity Trap: cg_001 (PCA) should be filtered"
        assert "cg_002" in match_ids, "cg_002 (HHA + Yiddish) should be in top 3"

    def test_continuity_override_full_pipeline(self):
        """HHA MORNING for client_003: cg_005 is #1 with continuity = 35."""
        client = get_client_by_id("client_003")
        req = _make_request("client_003", "2026-04-06", "MORNING", "HHA")
        matches = generate_matches(req, client, get_all_caregivers())
        assert len(matches) > 0
        assert matches[0].caregiver.id == "cg_005"
        assert matches[0].breakdown.continuity_score == 35.0

    def test_no_match_nursing_request(self):
        """NURSING request returns empty list (no nurse certifications in dataset)."""
        client = get_client_by_id("client_001")
        req = _make_request("client_001", "2026-04-06", "MORNING", "NURSING")
        matches = generate_matches(req, client, get_all_caregivers())
        assert matches == []

    def test_returns_list_of_scored_candidates(self):
        """Pipeline returns proper ScoredCandidate objects."""
        client = get_client_by_id("client_002")
        req = _make_request("client_002", "2026-04-06", "MORNING", "PCA")
        matches = generate_matches(req, client, get_all_caregivers())
        assert len(matches) > 0
        for m in matches:
            assert m.total_score > 0
            assert m.breakdown is not None
