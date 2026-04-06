import pytest
from models.schemas import (
    CareLevel,
    Certification,
    ElderlyClient,
    CaregiverEmployee,
    ServiceRequest,
    meets_certification_requirement,
    Neighborhood,
    Language,
    Shift,
    TransitMode,
    Gender,
    GenderPreference,
)


class TestCertificationHierarchy:
    def test_hha_requires_hha_certified(self):
        assert meets_certification_requirement(["HHA_CERTIFIED"], CareLevel.HHA)
        assert not meets_certification_requirement(["PCA_CERTIFIED"], CareLevel.HHA)
        assert not meets_certification_requirement(["CPR"], CareLevel.HHA)

    def test_pca_accepts_hha_or_pca(self):
        assert meets_certification_requirement(["PCA_CERTIFIED"], CareLevel.PCA)
        assert meets_certification_requirement(["HHA_CERTIFIED"], CareLevel.PCA)
        assert not meets_certification_requirement(["CPR"], CareLevel.PCA)

    def test_companion_accepts_hha_or_pca(self):
        assert meets_certification_requirement(["PCA_CERTIFIED"], CareLevel.COMPANION)
        assert meets_certification_requirement(["HHA_CERTIFIED"], CareLevel.COMPANION)

    def test_nursing_always_fails(self):
        assert not meets_certification_requirement(
            ["HHA_CERTIFIED", "PCA_CERTIFIED"], CareLevel.NURSING
        )

    def test_empty_certs_always_fails(self):
        assert not meets_certification_requirement([], CareLevel.HHA)
        assert not meets_certification_requirement([], CareLevel.PCA)


class TestElderlyClient:
    def test_valid_client(self):
        client = ElderlyClient(
            id="client_001",
            name="Miriam Goldstein",
            neighborhood="Upper East Side",
            required_care_level="HHA",
            special_conditions=["DEMENTIA"],
            languages_spoken=["English", "Yiddish"],
            historical_caregivers=["cg_002"],
            preferences={"gender_preference": "FEMALE"},
        )
        assert client.id == "client_001"
        assert client.neighborhood == Neighborhood.UPPER_EAST_SIDE
        assert client.required_care_level == CareLevel.HHA
        assert client.preferences.gender_preference == GenderPreference.FEMALE

    def test_client_defaults(self):
        client = ElderlyClient(
            id="c1",
            name="Test",
            neighborhood="Chelsea",
            required_care_level="PCA",
            languages_spoken=["English"],
        )
        assert client.special_conditions == []
        assert client.historical_caregivers == []
        assert client.preferences.gender_preference == GenderPreference.ANY

    def test_invalid_neighborhood_raises(self):
        with pytest.raises(Exception):
            ElderlyClient(
                id="c1",
                name="Test",
                neighborhood="Brooklyn",
                required_care_level="PCA",
                languages_spoken=["English"],
            )


class TestCaregiverEmployee:
    def test_valid_caregiver(self):
        cg = CaregiverEmployee(
            id="cg_001",
            name="Sarah Jenkins",
            base_neighborhood="Upper East Side",
            transit_mode="WALKING",
            certifications=["PCA_CERTIFIED", "CPR"],
            languages=["English"],
            availability={"monday": ["MORNING", "AFTERNOON"]},
            rating=4.8,
            gender="FEMALE",
        )
        assert cg.base_neighborhood == Neighborhood.UPPER_EAST_SIDE
        assert cg.transit_mode == TransitMode.WALKING
        assert cg.rating == 4.8

    def test_invalid_rating_raises(self):
        with pytest.raises(Exception):
            CaregiverEmployee(
                id="cg_x",
                name="Bad",
                base_neighborhood="Chelsea",
                transit_mode="SUBWAY",
                certifications=[],
                languages=["English"],
                availability={},
                rating=6.0,
                gender="MALE",
            )


class TestServiceRequest:
    def test_valid_request(self):
        req = ServiceRequest(
            request_id="req_001",
            client_id="client_001",
            requested_date="2026-04-10",
            requested_shift="MORNING",
            care_level="HHA",
        )
        assert req.requested_shift == Shift.MORNING
        assert req.care_level == CareLevel.HHA
