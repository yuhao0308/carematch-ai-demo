"use client";

import { useState, useEffect, useCallback } from "react";
import type {
  ScheduleEvent,
  ElderlyClient,
  MatchResult,
  EventRecommendationResponse,
} from "@/types";
import { getEventRecommendations, assignCaregiverToEvent } from "@/lib/api";
import { EventTypeBadge } from "./EventTypeBadge";
import { FreelancerPanel } from "./FreelancerPanel";

interface AssignmentModalProps {
  event: ScheduleEvent;
  clients: ElderlyClient[];
  onAssign: (updatedEvent: ScheduleEvent) => void;
  onClose: () => void;
}

export function AssignmentModal({
  event,
  clients,
  onAssign,
  onClose,
}: AssignmentModalProps) {
  const [recommendations, setRecommendations] = useState<MatchResult[]>([]);
  const [allOccupied, setAllOccupied] = useState(false);
  const [loading, setLoading] = useState(true);
  const [assigning, setAssigning] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [showFreelancerPanel, setShowFreelancerPanel] = useState(false);

  const client = event.client_ids[0]
    ? clients.find((c) => c.id === event.client_ids[0])
    : null;

  const isCommunityOrProgram =
    client?.client_type === "COMMUNITY" ||
    client?.client_type === "GOVERNMENT_PROGRAM";

  const fetchRecs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data: EventRecommendationResponse =
        await getEventRecommendations(event.id);
      setRecommendations(data.recommendations);
      setAllOccupied(data.all_occupied);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to load recommendations");
    } finally {
      setLoading(false);
    }
  }, [event.id]);

  useEffect(() => {
    fetchRecs();
  }, [fetchRecs]);

  const handleAssign = async (caregiverId: string) => {
    setAssigning(caregiverId);
    try {
      const result = await assignCaregiverToEvent(event.id, caregiverId);
      onAssign(result.event);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Assignment failed");
    } finally {
      setAssigning(null);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div
        className="absolute inset-0 bg-black/40"
        onClick={onClose}
      />
      <div className="relative bg-white rounded-xl shadow-2xl max-w-2xl w-full max-h-[85vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 rounded-t-xl">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h2 className="text-lg font-bold text-gray-900">{event.title}</h2>
              <div className="mt-1 flex items-center gap-2 flex-wrap">
                <EventTypeBadge eventType={event.event_type} />
                <span className="text-sm text-gray-500">
                  {event.date} &middot; {event.shift}
                </span>
                <span className="text-xs px-2 py-0.5 rounded-full bg-gray-100 text-gray-600">
                  {event.care_level}
                </span>
              </div>
              {client && (
                <p className="mt-1 text-sm text-gray-600">
                  Client: {client.name}
                  {isCommunityOrProgram && client.member_count && (
                    <span className="ml-2 text-indigo-600 font-medium">
                      ({client.member_count} individuals in{" "}
                      {client.client_type === "COMMUNITY" ? "community" : "program"})
                    </span>
                  )}
                </p>
              )}
              {event.notes && (
                <p className="mt-1 text-xs text-gray-400 italic">{event.notes}</p>
              )}
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 text-xl leading-none p-1"
            >
              &times;
            </button>
          </div>
        </div>

        {/* Body */}
        <div className="px-6 py-4 space-y-4">
          {/* Freelancer Banner — urgent when all occupied */}
          {allOccupied && (
            <div className="bg-amber-50 border border-amber-300 rounded-lg p-4 flex items-start gap-3">
              <span className="text-2xl">&#128188;</span>
              <div>
                <p className="text-sm font-semibold text-amber-800">
                  All internal employees occupied for this time slot
                </p>
                <p className="text-xs text-amber-600 mt-0.5">
                  Consider finding a freelancer from the market for this assignment.
                </p>
                <button
                  onClick={() => setShowFreelancerPanel(true)}
                  className="mt-2 text-xs font-medium text-amber-700 border border-amber-400 rounded-lg px-3 py-1.5 hover:bg-amber-100 transition-colors"
                >
                  Find Freelancer
                </button>
              </div>
            </div>
          )}

          {/* Loading State */}
          {loading && (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-indigo-600" />
              <p className="mt-3 text-sm text-gray-500">
                Analyzing available caregivers...
              </p>
            </div>
          )}

          {/* Error */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-3 text-sm text-red-700">
              {error}
            </div>
          )}

          {/* Recommendations */}
          {!loading && recommendations.length > 0 && (
            <>
              <h3 className="text-sm font-semibold text-gray-700">
                {allOccupied
                  ? "Best matches (currently assigned elsewhere):"
                  : "Recommended Caregivers"}
              </h3>
              <div className="space-y-3">
                {recommendations.map((rec, i) => (
                  <RecommendationCard
                    key={rec.caregiver.id}
                    result={rec}
                    rank={i + 1}
                    onAssign={() => handleAssign(rec.caregiver.id)}
                    assigning={assigning === rec.caregiver.id}
                    disabled={assigning !== null}
                  />
                ))}
              </div>
            </>
          )}

          {!loading && recommendations.length === 0 && !error && (
            <div className="text-center py-8">
              <p className="text-gray-500 text-sm">
                No eligible caregivers found for this event.
              </p>
            </div>
          )}

          {/* Freelancer link — always visible when not all occupied */}
          {!loading && !allOccupied && (
            <div className="border-t border-gray-100 pt-3 text-center">
              <button
                onClick={() => setShowFreelancerPanel(true)}
                className="text-xs text-amber-600 hover:text-amber-700 font-medium transition-colors"
              >
                Need outside help? Find a Freelancer &rarr;
              </button>
            </div>
          )}
        </div>

        {showFreelancerPanel && (
          <FreelancerPanel onClose={() => setShowFreelancerPanel(false)} />
        )}
      </div>
    </div>
  );
}

function RecommendationCard({
  result,
  rank,
  onAssign,
  assigning,
  disabled,
}: {
  result: MatchResult;
  rank: number;
  onAssign: () => void;
  assigning: boolean;
  disabled: boolean;
}) {
  const cg = result.caregiver;
  const scoreColor =
    result.score >= 70
      ? "text-green-600"
      : result.score >= 50
        ? "text-amber-600"
        : "text-red-600";

  return (
    <div className="border border-gray-200 rounded-lg p-4 hover:border-indigo-200 transition-colors">
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-3">
          <span
            className={`flex items-center justify-center w-7 h-7 rounded-full text-xs font-bold ${
              rank === 1
                ? "bg-indigo-600 text-white"
                : "bg-gray-200 text-gray-600"
            }`}
          >
            #{rank}
          </span>
          <div>
            <p className="font-semibold text-gray-900">{cg.name}</p>
            <p className="text-xs text-gray-500">
              {cg.base_neighborhood} &middot; {cg.transit_mode}
            </p>
          </div>
        </div>
        <div className="text-right">
          <p className={`text-2xl font-bold ${scoreColor}`}>
            {Math.round(result.score)}%
          </p>
        </div>
      </div>

      <div className="mt-2 flex flex-wrap gap-1">
        {cg.certifications.map((cert) => (
          <span
            key={cert}
            className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-700"
          >
            {cert.replace(/_/g, " ")}
          </span>
        ))}
      </div>

      <p className="mt-1 text-xs text-gray-500">
        Languages: {cg.languages.join(", ")} &middot; Rating: {cg.rating}/5.0
      </p>

      {result.explanation && (
        <div className="mt-3 bg-indigo-50 rounded-lg p-3">
          <p className="text-sm text-indigo-900 leading-relaxed">
            {result.explanation}
          </p>
        </div>
      )}

      <div className="mt-3 flex justify-end">
        <button
          onClick={onAssign}
          disabled={disabled}
          className={`text-sm font-medium px-4 py-1.5 rounded-lg transition-colors ${
            assigning
              ? "bg-indigo-200 text-indigo-500 cursor-wait"
              : disabled
                ? "bg-gray-100 text-gray-400 cursor-not-allowed"
                : "bg-indigo-600 text-white hover:bg-indigo-700 cursor-pointer"
          }`}
        >
          {assigning ? "Assigning..." : "Assign"}
        </button>
      </div>
    </div>
  );
}
