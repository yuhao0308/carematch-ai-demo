"use client";

import { useState, useEffect, useCallback } from "react";
import { fetchSeedData, generateMatch, queryMatch, resetData } from "@/lib/api";
import type { ElderlyClient, MatchResult, MatchRequest, CaregiverEmployee, ScheduleEvent } from "@/types";

interface QAEntry {
  question: string;
  answer: string;
}

export function useMatchEngine() {
  const [clients, setClients] = useState<ElderlyClient[]>([]);
  const [caregivers, setCaregivers] = useState<CaregiverEmployee[]>([]);
  const [events, setEvents] = useState<ScheduleEvent[]>([]);
  const [matches, setMatches] = useState<MatchResult[]>([]);
  const [contextId, setContextId] = useState<string | null>(null);
  const [processingTime, setProcessingTime] = useState<number | null>(null);
  const [qaThread, setQaThread] = useState<QAEntry[]>([]);

  const [loading, setLoading] = useState(false);
  const [queryLoading, setQueryLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [seedLoading, setSeedLoading] = useState(true);

  // Load seed data on mount
  useEffect(() => {
    fetchSeedData()
      .then((data) => {
        setClients(data.clients);
        setCaregivers(data.caregivers);
        setEvents(data.events || []);
      })
      .catch((e) => setError(e.message))
      .finally(() => setSeedLoading(false));
  }, []);

  const runMatch = useCallback(async (request: MatchRequest) => {
    setLoading(true);
    setError(null);
    setMatches([]);
    setContextId(null);
    setProcessingTime(null);
    setQaThread([]);
    try {
      const response = await generateMatch(request);
      setMatches(response.matches);
      setContextId(response.context_id);
      setProcessingTime(response.processing_time_ms);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Match generation failed");
    } finally {
      setLoading(false);
    }
  }, []);

  const askFollowUp = useCallback(
    async (question: string) => {
      if (!contextId) return;
      setQueryLoading(true);
      try {
        const response = await queryMatch(contextId, question);
        setQaThread((prev) => [...prev.slice(-4), { question, answer: response.answer }]);
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : "Query failed");
      } finally {
        setQueryLoading(false);
      }
    },
    [contextId]
  );

  const reset = useCallback(async () => {
    try {
      await resetData();
      setMatches([]);
      setContextId(null);
      setProcessingTime(null);
      setQaThread([]);
      setError(null);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Reset failed");
    }
  }, []);

  const updateEvent = useCallback((updatedEvent: ScheduleEvent) => {
    setEvents((prev) =>
      prev.map((e) => (e.id === updatedEvent.id ? updatedEvent : e))
    );
  }, []);

  return {
    clients,
    caregivers,
    events,
    updateEvent,
    matches,
    contextId,
    processingTime,
    qaThread,
    loading,
    queryLoading,
    seedLoading,
    error,
    runMatch,
    askFollowUp,
    reset,
  };
}
