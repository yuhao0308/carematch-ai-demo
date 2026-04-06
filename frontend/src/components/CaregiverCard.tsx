"use client";

import { useState } from "react";
import type { MatchResult } from "@/types";
import { ScoreBreakdown } from "./ScoreBreakdown";
import { AIExplanation } from "./AIExplanation";

const CERT_COLORS: Record<string, string> = {
  HHA_CERTIFIED: "bg-purple-100 text-purple-800",
  PCA_CERTIFIED: "bg-blue-100 text-blue-800",
  CPR: "bg-green-100 text-green-800",
  DEMENTIA_SPECIALIST: "bg-red-100 text-red-800",
  HOYER_LIFT_TRAINED: "bg-yellow-100 text-yellow-800",
  ALZHEIMERS_CARE: "bg-orange-100 text-orange-800",
};

interface CaregiverCardProps {
  result: MatchResult;
  rank: number;
  isExpanded: boolean;
  onToggle: () => void;
}

export function CaregiverCard({ result, rank, isExpanded, onToggle }: CaregiverCardProps) {
  const { caregiver, score, breakdown, explanation } = result;
  const isTop = rank === 1;

  return (
    <div
      className={`bg-white rounded-xl shadow-sm border transition-all duration-200 ${
        isTop ? "border-indigo-300 ring-2 ring-indigo-100" : "border-gray-200"
      }`}
    >
      <div className="p-5">
        {/* Header: Rank + Name + Score */}
        <div className="flex items-start justify-between mb-3">
          <div className="flex items-center gap-3">
            <span
              className={`flex items-center justify-center w-8 h-8 rounded-full text-sm font-bold ${
                isTop
                  ? "bg-indigo-600 text-white"
                  : "bg-gray-100 text-gray-800"
              }`}
            >
              #{rank}
            </span>
            <div>
              <h3 className="font-semibold text-gray-900">{caregiver.name}</h3>
              <p className="text-xs text-gray-700">
                {caregiver.base_neighborhood} · {caregiver.transit_mode.toLowerCase()}
              </p>
            </div>
          </div>

          <div className="text-right">
            <div className={`text-2xl font-bold ${isTop ? "text-indigo-600" : "text-gray-700"}`}>
              {Math.round(score)}%
            </div>
            <div className="text-xs text-gray-600">Match</div>
          </div>
        </div>

        {/* Badges: Certifications + Languages */}
        <div className="flex flex-wrap gap-1.5 mb-3">
          {caregiver.certifications.map((cert) => (
            <span
              key={cert}
              className={`px-2 py-0.5 rounded text-xs font-medium ${CERT_COLORS[cert] || "bg-gray-100 text-gray-700"}`}
            >
              {cert.replace(/_/g, " ")}
            </span>
          ))}
        </div>

        <div className="flex items-center gap-4 text-xs text-gray-700 mb-3">
          <span>Languages: {caregiver.languages.join(", ")}</span>
        </div>

        {/* Score Breakdown */}
        <ScoreBreakdown breakdown={breakdown} />

        {/* Toggle AI Reasoning */}
        <button
          onClick={onToggle}
          className="mt-3 text-sm text-indigo-600 hover:text-indigo-800 font-medium transition-colors flex items-center gap-1"
        >
          <svg
            className={`w-4 h-4 transition-transform duration-200 ${isExpanded ? "rotate-90" : ""}`}
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={2}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
          </svg>
          {isExpanded ? "Hide AI Reasoning" : "View AI Reasoning"}
        </button>

        {/* Collapsible Explanation */}
        <div
          className={`overflow-hidden transition-all duration-300 ${
            isExpanded ? "max-h-96 opacity-100" : "max-h-0 opacity-0"
          }`}
        >
          <AIExplanation explanation={explanation} />
        </div>
      </div>
    </div>
  );
}
