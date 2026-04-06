"use client";

import type { ScheduleEvent, ElderlyClient, CaregiverEmployee } from "@/types";
import { EventCard } from "./EventCard";

const SHIFT_ORDER = ["MORNING", "AFTERNOON", "EVENING", "OVERNIGHT"];

interface DayColumnProps {
  date: string;
  events: ScheduleEvent[];
  clients: ElderlyClient[];
  caregivers: CaregiverEmployee[];
  onEventClick: (event: ScheduleEvent) => void;
  isToday?: boolean;
}

function formatDate(dateStr: string): { dayName: string; dayNum: string; monthShort: string } {
  const d = new Date(dateStr + "T12:00:00");
  return {
    dayName: d.toLocaleDateString("en-US", { weekday: "short" }),
    dayNum: d.getDate().toString(),
    monthShort: d.toLocaleDateString("en-US", { month: "short" }),
  };
}

export function DayColumn({
  date,
  events,
  clients,
  caregivers,
  onEventClick,
  isToday,
}: DayColumnProps) {
  const { dayName, dayNum, monthShort } = formatDate(date);

  const eventsByShift: Record<string, ScheduleEvent[]> = {};
  for (const shift of SHIFT_ORDER) {
    eventsByShift[shift] = events
      .filter((e) => e.shift === shift)
      .sort((a, b) => a.title.localeCompare(b.title));
  }

  const isWeekend = new Date(date + "T12:00:00").getDay() % 6 === 0;

  return (
    <div
      className={`flex flex-col min-w-[160px] ${
        isToday ? "ring-2 ring-indigo-400 rounded-lg" : ""
      }`}
    >
      <div
        className={`text-center py-2 rounded-t-lg border-b ${
          isWeekend ? "bg-gray-100" : "bg-white"
        } ${isToday ? "bg-indigo-50" : ""}`}
      >
        <p className="text-xs text-gray-500 font-medium">{dayName}</p>
        <p className="text-lg font-bold text-gray-900">{dayNum}</p>
        <p className="text-[10px] text-gray-400">{monthShort}</p>
      </div>

      <div className="flex-1 bg-white p-1.5 space-y-1 rounded-b-lg border-x border-b border-gray-200 min-h-[120px]">
        {SHIFT_ORDER.map((shift) =>
          eventsByShift[shift].map((event) => (
            <EventCard
              key={event.id}
              event={event}
              clients={clients}
              caregivers={caregivers}
              onClick={onEventClick}
            />
          ))
        )}
        {events.length === 0 && (
          <p className="text-[10px] text-gray-300 text-center pt-4">No events</p>
        )}
      </div>
    </div>
  );
}
