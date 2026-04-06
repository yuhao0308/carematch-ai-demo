export interface ClientPreferences {
  gender_preference: "MALE" | "FEMALE" | "ANY";
}

export type ClientType = "INDIVIDUAL" | "COMMUNITY" | "GOVERNMENT_PROGRAM";

export interface ElderlyClient {
  id: string;
  name: string;
  neighborhood: string;
  required_care_level: "COMPANION" | "PCA" | "HHA" | "NURSING";
  special_conditions: string[];
  languages_spoken: string[];
  historical_caregivers: string[];
  preferences: ClientPreferences;
  client_type?: ClientType;
  member_count?: number | null;
  member_ids?: string[] | null;
}

export interface CaregiverEmployee {
  id: string;
  name: string;
  base_neighborhood: string;
  transit_mode: "SUBWAY" | "CAR" | "WALKING";
  certifications: string[];
  languages: string[];
  availability: Record<string, string[]>;
  rating: number;
  gender: "MALE" | "FEMALE";
}

export interface ScoreBreakdown {
  continuity_score: number;
  proximity_score: number;
  skill_score: number;
  rating_score: number;
}

export interface MatchResult {
  caregiver: CaregiverEmployee;
  score: number;
  breakdown: ScoreBreakdown;
  explanation: string | null;
}

export interface MatchResponse {
  status: string;
  processing_time_ms: number;
  context_id: string | null;
  matches: MatchResult[];
}

export interface SeedData {
  clients: ElderlyClient[];
  caregivers: CaregiverEmployee[];
  events: ScheduleEvent[];
}

export interface MatchRequest {
  client_id: string;
  requested_date: string;
  requested_shift: "MORNING" | "AFTERNOON" | "EVENING" | "OVERNIGHT";
  care_level: "COMPANION" | "PCA" | "HHA" | "NURSING";
}

export interface QueryResponse {
  status: string;
  answer: string;
}

// --- Schedule Types ---

export type EventType =
  | "WELLNESS_CALL"
  | "TRANSPORTATION"
  | "OUTING"
  | "PHYSICAL_THERAPY"
  | "MEDICAL_EXAM"
  | "CRUISE_TRANSPORT"
  | "HOLIDAY_EVENT"
  | "GENERAL_VISIT";

export type EventStatus = "ASSIGNED" | "UNASSIGNED" | "PENDING" | "IN_PROGRESS";

export interface ScheduleEvent {
  id: string;
  title: string;
  date: string;
  shift: "MORNING" | "AFTERNOON" | "EVENING" | "OVERNIGHT";
  event_type: EventType;
  client_ids: string[];
  assigned_caregiver_id: string | null;
  status: EventStatus;
  care_level: string;
  notes: string | null;
}

export interface EventRecommendationResponse {
  event: ScheduleEvent;
  recommendations: MatchResult[];
  all_occupied: boolean;
}

// --- Auth Types (demo only) ---

export interface DemoUser {
  email: string;
  name: string;
  role: "manager" | "caregiver";
  caregiverId?: string;
}
