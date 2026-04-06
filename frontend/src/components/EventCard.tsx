"use client";

import type { ScheduleEvent, ElderlyClient, CaregiverEmployee } from "@/types";
import { EventTypeBadge } from "./EventTypeBadge";

const STATUS_STYLES: Record<string, string> = {
  ASSIGNED: "bg-green-50 border-green-300 hover:bg-green-100",
  UNASSIGNED: "bg-red-50 border-red-300 border-dashed hover:bg-red-100",
  PENDING: "bg-amber-50 border-amber-300 hover:bg-amber-100",
  IN_PROGRESS: "bg-blue-50 border-blue-300 hover:bg-blue-100",
};

interface EventCardProps {
  event: ScheduleEvent;
  clients: ElderlyClient[];
  caregivers: CaregiverEmployee[];
  onClick: (event: ScheduleEvent) => void;
}

export function EventCard({ event, clients, caregivers, onClick }: EventCardProps) {
  const style = STATUS_STYLES[event.status] || STATUS_STYLES.UNASSIGNED;

  const client = event.client_ids[0]
    ? clients.find((c) => c.id === event.client_ids[0])
    : null;

  const caregiver = event.assigned_caregiver_id
    ? caregivers.find((cg) => cg.id === event.assigned_caregiver_id)
    : null;

  const isCommunityOrProgram =
    client?.client_type === "COMMUNITY" || client?.client_type === "GOVERNMENT_PROGRAM";

  return (
    <button
      onClick={() => onClick(event)}
      className={`w-full text-left border rounded-lg p-2 transition-colors cursor-pointer ${style}`}
    >
      <div className="flex items-start justify-between gap-1">
        <p className="text-xs font-medium text-gray-900 leading-tight truncate flex-1">
          {event.title}
        </p>
      </div>

      <div className="mt-1 flex items-center gap-1 flex-wrap">
        <EventTypeBadge eventType={event.event_type} compact />
        <span className="text-[10px] text-gray-500">{event.shift}</span>
      </div>

      {isCommunityOrProgram && client?.member_count && (
        <p className="mt-0.5 text-[10px] text-indigo-600 font-medium">
          {client.member_count} individuals
        </p>
      )}

      <div className="mt-1">
        {caregiver ? (
          <p className="text-[10px] text-green-700 font-medium truncate">
            {caregiver.name}
          </p>
        ) : (
          <p className="text-[10px] text-red-600 font-medium">Unassigned</p>
        )}
      </div>
    </button>
  );
}
