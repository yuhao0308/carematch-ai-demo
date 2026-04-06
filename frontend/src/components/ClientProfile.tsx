"use client";

import type { ElderlyClient } from "@/types";

const CONDITION_COLORS: Record<string, string> = {
  DEMENTIA: "bg-red-100 text-red-800",
  MOBILITY_ISSUES: "bg-yellow-100 text-yellow-800",
  OXYGEN_THERAPY: "bg-blue-100 text-blue-800",
};

const CARE_LEVEL_COLORS: Record<string, string> = {
  COMPANION: "bg-green-100 text-green-800",
  PCA: "bg-blue-100 text-blue-800",
  HHA: "bg-purple-100 text-purple-800",
  NURSING: "bg-red-100 text-red-800",
};

export function ClientProfile({ client }: { client: ElderlyClient }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-semibold text-gray-900">{client.name}</h2>
        <span
          className={`px-3 py-1 rounded-full text-sm font-medium ${CARE_LEVEL_COLORS[client.required_care_level] || "bg-gray-100 text-gray-800"}`}
        >
          {client.required_care_level}
        </span>
      </div>

      <div className="space-y-3 text-sm text-gray-800">
        <div className="flex items-center gap-2">
          <span className="font-medium text-gray-900">Neighborhood:</span>
          <span>{client.neighborhood}</span>
        </div>

        <div className="flex items-center gap-2">
          <span className="font-medium text-gray-900">Languages:</span>
          <span>{client.languages_spoken.join(", ")}</span>
        </div>

        {client.special_conditions.length > 0 && (
          <div>
            <span className="font-medium text-gray-900">Conditions:</span>
            <div className="flex flex-wrap gap-1.5 mt-1">
              {client.special_conditions.map((condition) => (
                <span
                  key={condition}
                  className={`px-2 py-0.5 rounded text-xs font-medium ${CONDITION_COLORS[condition] || "bg-gray-100 text-gray-700"}`}
                >
                  {condition.replace(/_/g, " ")}
                </span>
              ))}
            </div>
          </div>
        )}

        {client.preferences.gender_preference !== "ANY" && (
          <div className="flex items-center gap-2">
            <span className="font-medium text-gray-900">Gender Pref:</span>
            <span>{client.preferences.gender_preference}</span>
          </div>
        )}

        {client.historical_caregivers.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="font-medium text-gray-900">Prior Caregivers:</span>
            <span className="text-indigo-600 font-medium">
              {client.historical_caregivers.length} on record
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
