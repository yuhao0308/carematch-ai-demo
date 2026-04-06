"use client";

import { useState } from "react";
import type { ElderlyClient, MatchRequest } from "@/types";

interface RequestFormProps {
  client: ElderlyClient;
  onSubmit: (request: MatchRequest) => void;
  loading: boolean;
}

const SHIFTS = ["MORNING", "AFTERNOON", "EVENING", "OVERNIGHT"] as const;
const CARE_LEVELS = ["COMPANION", "PCA", "HHA", "NURSING"] as const;

export function RequestForm({ client, onSubmit, loading }: RequestFormProps) {
  const [date, setDate] = useState("");
  const [shift, setShift] = useState<(typeof SHIFTS)[number]>("MORNING");
  const [careLevel, setCareLevel] = useState<(typeof CARE_LEVELS)[number]>(
    client.required_care_level as (typeof CARE_LEVELS)[number]
  );

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!date) return;
    onSubmit({
      client_id: client.id,
      requested_date: date,
      requested_shift: shift,
      care_level: careLevel,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 space-y-4">
      <h3 className="text-lg font-semibold text-gray-900">Service Request</h3>

      <div>
        <label className="block text-sm font-medium text-gray-900 mb-1">Date</label>
        <input
          type="date"
          value={date}
          onChange={(e) => setDate(e.target.value)}
          required
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-900 mb-1">Shift</label>
        <select
          value={shift}
          onChange={(e) => setShift(e.target.value as (typeof SHIFTS)[number])}
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
        >
          {SHIFTS.map((s) => (
            <option key={s} value={s}>{s}</option>
          ))}
        </select>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-900 mb-1">Care Level</label>
        <select
          value={careLevel}
          onChange={(e) => setCareLevel(e.target.value as (typeof CARE_LEVELS)[number])}
          className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
        >
          {CARE_LEVELS.map((cl) => (
            <option key={cl} value={cl}>{cl}</option>
          ))}
        </select>
      </div>

      <button
        type="submit"
        disabled={loading || !date}
        className="w-full bg-indigo-600 text-white rounded-lg px-4 py-3 text-sm font-semibold hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {loading ? (
          <span className="flex items-center justify-center gap-2">
            <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            Analyzing 50 caregivers...
          </span>
        ) : (
          "Generate AI Match"
        )}
      </button>
    </form>
  );
}
