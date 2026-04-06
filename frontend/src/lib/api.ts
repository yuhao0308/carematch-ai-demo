import type { SeedData, MatchRequest, MatchResponse, QueryResponse, EventRecommendationResponse, ScheduleEvent } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || `API error: ${res.status}`);
  }
  return res.json();
}

export async function fetchSeedData(): Promise<SeedData> {
  return apiFetch<SeedData>("/api/v1/data/seed");
}

export async function generateMatch(request: MatchRequest): Promise<MatchResponse> {
  return apiFetch<MatchResponse>("/api/v1/match/generate", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function queryMatch(contextId: string, question: string): Promise<QueryResponse> {
  return apiFetch<QueryResponse>("/api/v1/match/query", {
    method: "POST",
    body: JSON.stringify({ match_context_id: contextId, question }),
  });
}

export async function resetData(): Promise<void> {
  await apiFetch("/api/v1/admin/reset", { method: "POST" });
}

// --- Schedule API ---

export async function getEventRecommendations(eventId: string): Promise<EventRecommendationResponse> {
  return apiFetch<EventRecommendationResponse>("/api/v1/schedule/recommend", {
    method: "POST",
    body: JSON.stringify({ event_id: eventId }),
  });
}

export async function assignCaregiverToEvent(
  eventId: string,
  caregiverId: string
): Promise<{ status: string; event: ScheduleEvent }> {
  return apiFetch("/api/v1/schedule/assign", {
    method: "POST",
    body: JSON.stringify({ event_id: eventId, caregiver_id: caregiverId }),
  });
}

export async function confirmAssignment(
  eventId: string
): Promise<{ status: string; event: ScheduleEvent }> {
  return apiFetch("/api/v1/schedule/confirm", {
    method: "POST",
    body: JSON.stringify({ event_id: eventId }),
  });
}
