"use client";

import { useState } from "react";
import type { MatchResult } from "@/types";
import { CaregiverCard } from "./CaregiverCard";

interface MatchResultsProps {
  matches: MatchResult[];
  processingTime: number | null;
  loading: boolean;
}

function LoadingSkeleton() {
  return (
    <div className="space-y-4">
      {[1, 2, 3].map((i) => (
        <div key={i} className="bg-white rounded-xl border border-gray-200 p-5 animate-pulse">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-8 h-8 rounded-full bg-gray-200" />
            <div className="space-y-1.5">
              <div className="h-4 w-32 bg-gray-200 rounded" />
              <div className="h-3 w-24 bg-gray-100 rounded" />
            </div>
          </div>
          <div className="space-y-2">
            <div className="h-2 bg-gray-100 rounded-full" />
            <div className="h-2 bg-gray-100 rounded-full" />
            <div className="h-2 bg-gray-100 rounded-full w-3/4" />
          </div>
        </div>
      ))}
    </div>
  );
}

export function MatchResults({ matches, processingTime, loading }: MatchResultsProps) {
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null);

  if (loading) return <LoadingSkeleton />;

  if (matches.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
        <div className="text-gray-600 text-4xl mb-3">&#x1F50D;</div>
        <h3 className="text-gray-800 font-medium">No matches yet</h3>
        <p className="text-sm text-gray-600 mt-1">
          Select a client and submit a service request to generate AI-powered matches.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {processingTime !== null && (
        <p className="text-xs text-gray-600 text-right">
          Matched in {(processingTime / 1000).toFixed(1)}s
        </p>
      )}
      {matches.map((result, index) => (
        <CaregiverCard
          key={result.caregiver.id}
          result={result}
          rank={index + 1}
          isExpanded={expandedIndex === index}
          onToggle={() => setExpandedIndex(expandedIndex === index ? null : index)}
        />
      ))}
    </div>
  );
}
