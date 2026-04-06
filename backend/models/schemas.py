from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# --- Domain Enumerations ---

class CareLevel(str, Enum):
    COMPANION = "COMPANION"
    PCA = "PCA"
    HHA = "HHA"
    NURSING = "NURSING"


class Neighborhood(str, Enum):
    UPPER_WEST_SIDE = "Upper West Side"
    UPPER_EAST_SIDE = "Upper East Side"
    HARLEM = "Harlem"
    CHELSEA = "Chelsea"
    LOWER_EAST_SIDE = "Lower East Side"
    GREENWICH_VILLAGE = "Greenwich Village"
    WASHINGTON_HEIGHTS = "Washington Heights"


class Certification(str, Enum):
    HHA_CERTIFIED = "HHA_CERTIFIED"
    PCA_CERTIFIED = "PCA_CERTIFIED"
    CPR = "CPR"
    DEMENTIA_SPECIALIST = "DEMENTIA_SPECIALIST"
    HOYER_LIFT_TRAINED = "HOYER_LIFT_TRAINED"
    ALZHEIMERS_CARE = "ALZHEIMERS_CARE"


class Language(str, Enum):
    ENGLISH = "English"
    SPANISH = "Spanish"
    MANDARIN = "Mandarin"
    RUSSIAN = "Russian"
    YIDDISH = "Yiddish"
    POLISH = "Polish"
    ITALIAN = "Italian"


class Shift(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"
    OVERNIGHT = "OVERNIGHT"


class TransitMode(str, Enum):
    SUBWAY = "SUBWAY"
    CAR = "CAR"
    WALKING = "WALKING"


class GenderPreference(str, Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"
    ANY = "ANY"


class Gender(str, Enum):
    MALE = "MALE"
    FEMALE = "FEMALE"


class EventType(str, Enum):
    WELLNESS_CALL = "WELLNESS_CALL"
    TRANSPORTATION = "TRANSPORTATION"
    OUTING = "OUTING"
    PHYSICAL_THERAPY = "PHYSICAL_THERAPY"
    MEDICAL_EXAM = "MEDICAL_EXAM"
    CRUISE_TRANSPORT = "CRUISE_TRANSPORT"
    HOLIDAY_EVENT = "HOLIDAY_EVENT"
    GENERAL_VISIT = "GENERAL_VISIT"


class ClientType(str, Enum):
    INDIVIDUAL = "INDIVIDUAL"
    COMMUNITY = "COMMUNITY"
    GOVERNMENT_PROGRAM = "GOVERNMENT_PROGRAM"


class EventStatus(str, Enum):
    ASSIGNED = "ASSIGNED"
    UNASSIGNED = "UNASSIGNED"
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"


# --- Certification Hierarchy ---

# HHA > PCA > COMPANION. HHA can fulfill PCA/COMPANION. PCA can fulfill COMPANION but NOT HHA.
_CERTIFICATION_HIERARCHY = {
    CareLevel.HHA: {Certification.HHA_CERTIFIED},
    CareLevel.PCA: {Certification.HHA_CERTIFIED, Certification.PCA_CERTIFIED},
    CareLevel.COMPANION: {Certification.HHA_CERTIFIED, Certification.PCA_CERTIFIED},
}


def meets_certification_requirement(
    caregiver_certs: list[str], required_level: CareLevel
) -> bool:
    """Check if caregiver holds a certification that satisfies the required care level."""
    if required_level == CareLevel.NURSING:
        return False  # NURSING not fulfillable by any caregiver in this demo
    allowed = _CERTIFICATION_HIERARCHY.get(required_level, set())
    return any(cert in {c.value for c in allowed} for cert in caregiver_certs)


# --- Core Entity Models ---

class ClientPreferences(BaseModel):
    gender_preference: GenderPreference = GenderPreference.ANY


class ElderlyClient(BaseModel):
    id: str
    name: str
    neighborhood: Neighborhood
    required_care_level: CareLevel
    special_conditions: list[str] = Field(default_factory=list)
    languages_spoken: list[Language]
    historical_caregivers: list[str] = Field(default_factory=list)
    preferences: ClientPreferences = Field(default_factory=ClientPreferences)
    client_type: ClientType = ClientType.INDIVIDUAL
    member_count: Optional[int] = None
    member_ids: Optional[list[str]] = None


class CaregiverEmployee(BaseModel):
    id: str
    name: str
    base_neighborhood: Neighborhood
    transit_mode: TransitMode
    certifications: list[str]
    languages: list[Language]
    availability: dict[str, list[Shift]]
    rating: float = Field(ge=1.0, le=5.0)
    gender: Gender


class ServiceRequest(BaseModel):
    request_id: str
    client_id: str
    requested_date: str  # ISO date string
    requested_shift: Shift
    care_level: CareLevel


# --- Scoring Output Models ---

class ScoreBreakdown(BaseModel):
    continuity_score: float
    proximity_score: float
    skill_score: float
    rating_score: float


class ScoredCandidate(BaseModel):
    caregiver: CaregiverEmployee
    total_score: float
    breakdown: ScoreBreakdown


# --- API Request/Response Models ---

class MatchRequest(BaseModel):
    client_id: str
    requested_date: str
    requested_shift: Shift
    care_level: CareLevel


class MatchResult(BaseModel):
    caregiver: CaregiverEmployee
    score: float
    breakdown: ScoreBreakdown
    explanation: Optional[str] = None


class MatchResponse(BaseModel):
    status: str
    processing_time_ms: int
    context_id: Optional[str] = None
    matches: list[MatchResult]


class QueryRequest(BaseModel):
    match_context_id: str
    question: str


class QueryResponse(BaseModel):
    status: str
    answer: str


# --- Schedule Event Models ---

class ScheduleEvent(BaseModel):
    id: str
    title: str
    date: str  # ISO date string
    shift: Shift
    event_type: EventType
    client_ids: list[str]
    assigned_caregiver_id: Optional[str] = None
    status: EventStatus
    care_level: CareLevel
    notes: Optional[str] = None


class EventRecommendationRequest(BaseModel):
    event_id: str


class EventRecommendationResponse(BaseModel):
    event: ScheduleEvent
    recommendations: list[MatchResult]
    all_occupied: bool


class AssignRequest(BaseModel):
    event_id: str
    caregiver_id: str


class ConfirmRequest(BaseModel):
    event_id: str


class ScheduleResponse(BaseModel):
    events: list[ScheduleEvent]
    date_range: dict
