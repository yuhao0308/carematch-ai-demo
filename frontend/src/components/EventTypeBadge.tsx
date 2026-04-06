"use client";

import type { EventType } from "@/types";

const EVENT_TYPE_CONFIG: Record<
  EventType,
  { label: string; icon: string; color: string }
> = {
  WELLNESS_CALL: {
    label: "Wellness Call",
    icon: "\u260E",
    color: "bg-blue-100 text-blue-700",
  },
  TRANSPORTATION: {
    label: "Transport",
    icon: "\uD83D\uDE97",
    color: "bg-purple-100 text-purple-700",
  },
  OUTING: {
    label: "Outing",
    icon: "\uD83C\uDFAD",
    color: "bg-pink-100 text-pink-700",
  },
  PHYSICAL_THERAPY: {
    label: "Physical Therapy",
    icon: "\uD83C\uDFCB",
    color: "bg-orange-100 text-orange-700",
  },
  MEDICAL_EXAM: {
    label: "Medical Exam",
    icon: "\uD83C\uDFE5",
    color: "bg-red-100 text-red-700",
  },
  CRUISE_TRANSPORT: {
    label: "Cruise Transport",
    icon: "\uD83D\uDEA2",
    color: "bg-cyan-100 text-cyan-700",
  },
  HOLIDAY_EVENT: {
    label: "Holiday",
    icon: "\u2B50",
    color: "bg-yellow-100 text-yellow-700",
  },
  GENERAL_VISIT: {
    label: "Visit",
    icon: "\uD83D\uDCCB",
    color: "bg-gray-100 text-gray-700",
  },
};

interface EventTypeBadgeProps {
  eventType: EventType;
  compact?: boolean;
}

export function EventTypeBadge({ eventType, compact }: EventTypeBadgeProps) {
  const config = EVENT_TYPE_CONFIG[eventType];
  if (!config) return null;

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ${config.color}`}
    >
      <span>{config.icon}</span>
      {!compact && <span>{config.label}</span>}
    </span>
  );
}
