"use client";

import type { ScoreBreakdown as ScoreBreakdownType } from "@/types";

const SEGMENTS = [
  { key: "continuity_score" as const, label: "Continuity", max: 35, color: "bg-indigo-500" },
  { key: "proximity_score" as const, label: "Proximity", max: 30, color: "bg-emerald-500" },
  { key: "skill_score" as const, label: "Skill", max: 20, color: "bg-amber-500" },
  { key: "rating_score" as const, label: "Rating", max: 15, color: "bg-rose-400" },
];

export function ScoreBreakdown({ breakdown }: { breakdown: ScoreBreakdownType }) {
  return (
    <div className="space-y-2">
      {SEGMENTS.map(({ key, label, max, color }) => {
        const value = breakdown[key];
        const pct = (value / max) * 100;
        return (
          <div key={key} className="flex items-center gap-2 text-xs">
            <span className="w-20 text-gray-800 font-medium">{label}</span>
            <div className="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
              <div
                className={`${color} h-full rounded-full transition-all duration-500`}
                style={{ width: `${pct}%` }}
              />
            </div>
            <span className="w-12 text-right text-gray-700 tabular-nums">
              {value}/{max}
            </span>
          </div>
        );
      })}
    </div>
  );
}
