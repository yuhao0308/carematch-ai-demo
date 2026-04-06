"use client";

import { useState, useMemo } from "react";
import type { ScheduleEvent, ElderlyClient, CaregiverEmployee } from "@/types";
import { DayColumn } from "./DayColumn";
import { AssignmentModal } from "./AssignmentModal";
import { EventDetailPopup } from "./EventDetailPopup";

interface CalendarViewProps {
  events: ScheduleEvent[];
  clients: ElderlyClient[];
  caregivers: CaregiverEmployee[];
  onEventUpdate: (updatedEvent: ScheduleEvent) => void;
  userRole?: "manager" | "caregiver";
}

function getDatesInRange(events: ScheduleEvent[]): string[] {
  if (events.length === 0) return [];
  const dates = events.map((e) => e.date);
  const min = dates.reduce((a, b) => (a < b ? a : b));
  const max = dates.reduce((a, b) => (a > b ? a : b));

  const result: string[] = [];
  const current = new Date(min + "T12:00:00");
  const end = new Date(max + "T12:00:00");
  while (current <= end) {
    result.push(current.toISOString().split("T")[0]);
    current.setDate(current.getDate() + 1);
  }
  return result;
}

export function CalendarView({
  events,
  clients,
  caregivers,
  onEventUpdate,
  userRole = "manager",
}: CalendarViewProps) {
  const [selectedEvent, setSelectedEvent] = useState<ScheduleEvent | null>(null);
  const [showAssignment, setShowAssignment] = useState(false);

  const dates = useMemo(() => getDatesInRange(events), [events]);
  const today = new Date().toISOString().split("T")[0];

  const eventsByDate = useMemo(() => {
    const map: Record<string, ScheduleEvent[]> = {};
    for (const d of dates) map[d] = [];
    for (const e of events) {
      if (map[e.date]) map[e.date].push(e);
    }
    return map;
  }, [events, dates]);

  // Stats
  const totalEvents = events.length;
  const assignedCount = events.filter(
    (e) => e.status === "ASSIGNED" || e.status === "IN_PROGRESS"
  ).length;
  const unassignedCount = events.filter((e) => e.status === "UNASSIGNED").length;
  const pendingCount = events.filter((e) => e.status === "PENDING").length;

  const handleEventClick = (event: ScheduleEvent) => {
    setSelectedEvent(event);
    // Only open assignment modal for UNASSIGNED events (PENDING already has a caregiver)
    setShowAssignment(event.status === "UNASSIGNED");
  };

  const handleAssign = (updatedEvent: ScheduleEvent) => {
    onEventUpdate(updatedEvent);
    setSelectedEvent(null);
    setShowAssignment(false);
  };

  const handleConfirm = (updatedEvent: ScheduleEvent) => {
    onEventUpdate(updatedEvent);
    setSelectedEvent(null);
  };

  const handleReassign = () => {
    setShowAssignment(true);
  };

  const handleClose = () => {
    setSelectedEvent(null);
    setShowAssignment(false);
  };

  // Split dates into weeks
  const week1 = dates.slice(0, 7);
  const week2 = dates.slice(7, 14);

  if (events.length === 0) {
    return (
      <div className="text-center py-16">
        <p className="text-gray-500 text-sm">No upcoming assignments</p>
        <p className="text-gray-400 text-xs mt-1">
          {userRole === "caregiver"
            ? "You have no events assigned to you yet."
            : "No events found in the schedule."}
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Calendar Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-900">
            Schedule: {dates[0] && formatDateRange(dates[0], dates[dates.length - 1])}
          </h2>
          <p className="text-sm text-gray-500 mt-0.5">
            {totalEvents} events &middot;{" "}
            <span className="text-green-600">{assignedCount} assigned</span> &middot;{" "}
            <span className="text-red-600">{unassignedCount} unassigned</span>
            {pendingCount > 0 && (
              <>
                {" "}&middot;{" "}
                <span className="text-amber-600">{pendingCount} pending</span>
              </>
            )}
          </p>
        </div>

        {/* Legend */}
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 rounded bg-green-100 border border-green-300" />
            Assigned
          </span>
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 rounded bg-red-100 border border-red-300 border-dashed" />
            Unassigned
          </span>
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 rounded bg-amber-100 border border-amber-300" />
            Pending
          </span>
          <span className="flex items-center gap-1">
            <span className="w-3 h-3 rounded bg-blue-100 border border-blue-300" />
            In Progress
          </span>
        </div>
      </div>

      {/* Week 1 */}
      {week1.length > 0 && (
        <div>
          <p className="text-xs font-medium text-gray-400 mb-1">Week 1</p>
          <div className="grid grid-cols-7 gap-1">
            {week1.map((date) => (
              <DayColumn
                key={date}
                date={date}
                events={eventsByDate[date] || []}
                clients={clients}
                caregivers={caregivers}
                onEventClick={handleEventClick}
                isToday={date === today}
              />
            ))}
          </div>
        </div>
      )}

      {/* Week 2 */}
      {week2.length > 0 && (
        <div>
          <p className="text-xs font-medium text-gray-400 mb-1">Week 2</p>
          <div className="grid grid-cols-7 gap-1">
            {week2.map((date) => (
              <DayColumn
                key={date}
                date={date}
                events={eventsByDate[date] || []}
                clients={clients}
                caregivers={caregivers}
                onEventClick={handleEventClick}
                isToday={date === today}
              />
            ))}
          </div>
        </div>
      )}

      {/* Modals */}
      {selectedEvent && showAssignment && (
        <AssignmentModal
          event={selectedEvent}
          clients={clients}
          onAssign={handleAssign}
          onClose={handleClose}
        />
      )}

      {selectedEvent && !showAssignment && (
        <EventDetailPopup
          event={selectedEvent}
          clients={clients}
          caregivers={caregivers}
          onReassign={handleReassign}
          onConfirm={handleConfirm}
          onClose={handleClose}
          userRole={userRole}
        />
      )}
    </div>
  );
}

function formatDateRange(start: string, end: string): string {
  const s = new Date(start + "T12:00:00");
  const e = new Date(end + "T12:00:00");
  const sMonth = s.toLocaleDateString("en-US", { month: "long" });
  const eMonth = e.toLocaleDateString("en-US", { month: "long" });
  if (sMonth === eMonth) {
    return `${sMonth} ${s.getDate()}-${e.getDate()}, ${s.getFullYear()}`;
  }
  return `${sMonth} ${s.getDate()} - ${eMonth} ${e.getDate()}, ${s.getFullYear()}`;
}
