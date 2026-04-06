"use client";

import { useState } from "react";
import type { ScheduleEvent, ElderlyClient, CaregiverEmployee } from "@/types";
import { EventTypeBadge } from "./EventTypeBadge";
import { confirmAssignment } from "@/lib/api";

interface EventDetailPopupProps {
  event: ScheduleEvent;
  clients: ElderlyClient[];
  caregivers: CaregiverEmployee[];
  onReassign: () => void;
  onConfirm?: (updatedEvent: ScheduleEvent) => void;
  onClose: () => void;
  userRole?: "manager" | "caregiver";
}

export function EventDetailPopup({
  event,
  clients,
  caregivers,
  onReassign,
  onConfirm,
  onClose,
  userRole = "manager",
}: EventDetailPopupProps) {
  const [confirming, setConfirming] = useState(false);

  const client = event.client_ids[0]
    ? clients.find((c) => c.id === event.client_ids[0])
    : null;

  const caregiver = event.assigned_caregiver_id
    ? caregivers.find((cg) => cg.id === event.assigned_caregiver_id)
    : null;

  const handleConfirm = async () => {
    setConfirming(true);
    try {
      const result = await confirmAssignment(event.id);
      onConfirm?.(result.event);
    } catch {
      // Silently fail for demo
    } finally {
      setConfirming(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative bg-white rounded-xl shadow-2xl max-w-md w-full">
        <div className="px-6 py-4">
          <div className="flex items-start justify-between">
            <h2 className="text-lg font-bold text-gray-900 pr-4">{event.title}</h2>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 text-xl leading-none p-1"
            >
              &times;
            </button>
          </div>

          <div className="mt-3 space-y-3">
            <div className="flex items-center gap-2 flex-wrap">
              <EventTypeBadge eventType={event.event_type} />
              <span className="text-sm text-gray-500">
                {event.date} &middot; {event.shift}
              </span>
              <span className="text-xs px-2 py-0.5 rounded-full bg-gray-100 text-gray-600">
                {event.care_level}
              </span>
            </div>

            {client && (
              <div>
                <p className="text-xs text-gray-500 font-medium">Client</p>
                <p className="text-sm text-gray-900">{client.name}</p>
                {(client.client_type === "COMMUNITY" ||
                  client.client_type === "GOVERNMENT_PROGRAM") &&
                  client.member_count && (
                    <p className="text-xs text-indigo-600">
                      {client.member_count} individuals in{" "}
                      {client.client_type === "COMMUNITY" ? "community" : "program"}
                    </p>
                  )}
              </div>
            )}

            {caregiver && (
              <div>
                <p className="text-xs text-gray-500 font-medium">Assigned Caregiver</p>
                <p className="text-sm text-gray-900">
                  {caregiver.name}
                  {event.status === "PENDING" && (
                    <span className="ml-2 text-xs text-amber-600 font-medium">
                      Awaiting confirmation
                    </span>
                  )}
                </p>
                <p className="text-xs text-gray-500">
                  {caregiver.base_neighborhood} &middot; {caregiver.transit_mode} &middot;{" "}
                  Rating: {caregiver.rating}/5.0
                </p>
                <div className="mt-1 flex flex-wrap gap-1">
                  {caregiver.certifications.map((cert) => (
                    <span
                      key={cert}
                      className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-700"
                    >
                      {cert.replace(/_/g, " ")}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {event.notes && (
              <div>
                <p className="text-xs text-gray-500 font-medium">Notes</p>
                <p className="text-sm text-gray-600 italic">{event.notes}</p>
              </div>
            )}

            <div className="flex items-center gap-2 pt-2">
              <span
                className={`text-xs px-2 py-1 rounded-full font-medium ${
                  event.status === "ASSIGNED"
                    ? "bg-green-100 text-green-700"
                    : event.status === "IN_PROGRESS"
                      ? "bg-blue-100 text-blue-700"
                      : event.status === "PENDING"
                        ? "bg-amber-100 text-amber-700"
                        : "bg-red-100 text-red-700"
                }`}
              >
                {event.status.replace("_", " ")}
              </span>
            </div>
          </div>

          <div className="mt-4 flex justify-end gap-2">
            {event.status === "PENDING" && (
              <button
                onClick={handleConfirm}
                disabled={confirming}
                className={`text-sm font-medium px-4 py-1.5 rounded-lg transition-colors ${
                  confirming
                    ? "bg-green-200 text-green-500 cursor-wait"
                    : "bg-green-600 text-white hover:bg-green-700"
                }`}
              >
                {confirming ? "Confirming..." : "Confirm Assignment"}
              </button>
            )}
            {userRole === "manager" && (
              <button
                onClick={onReassign}
                className="text-sm font-medium px-4 py-1.5 rounded-lg border border-indigo-300 text-indigo-600 hover:bg-indigo-50 transition-colors"
              >
                Reassign
              </button>
            )}
            <button
              onClick={onClose}
              className="text-sm font-medium px-4 py-1.5 rounded-lg bg-gray-100 text-gray-600 hover:bg-gray-200 transition-colors"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
