"use client";

import type { DemoUser } from "@/types";

export type ViewTab = "schedule" | "match";

interface HeaderProps {
  onReset: () => void;
  activeView: ViewTab;
  onViewChange: (view: ViewTab) => void;
  user?: DemoUser;
  onSignOut?: () => void;
}

export function Header({
  onReset,
  activeView,
  onViewChange,
  user,
  onSignOut,
}: HeaderProps) {
  return (
    <header className="bg-white border-b border-gray-200 px-6 py-4">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <div className="flex items-center gap-8">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">CareMatch AI</h1>
            <p className="text-sm text-gray-800">
              Intelligent Caregiver Matching System
            </p>
          </div>

          <nav className="flex items-center gap-1 bg-gray-100 rounded-lg p-1">
            <button
              onClick={() => onViewChange("schedule")}
              className={`text-sm font-medium px-4 py-1.5 rounded-md transition-colors ${
                activeView === "schedule"
                  ? "bg-white text-indigo-600 shadow-sm"
                  : "text-gray-600 hover:text-gray-900"
              }`}
            >
              Schedule
            </button>
            {(!user || user.role === "manager") && (
              <button
                onClick={() => onViewChange("match")}
                className={`text-sm font-medium px-4 py-1.5 rounded-md transition-colors ${
                  activeView === "match"
                    ? "bg-white text-indigo-600 shadow-sm"
                    : "text-gray-600 hover:text-gray-900"
                }`}
              >
                Match
              </button>
            )}
          </nav>
        </div>

        <div className="flex items-center gap-4">
          {user && (
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-900 font-medium">
                Welcome, {user.name}
              </span>
              <span
                className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                  user.role === "manager"
                    ? "bg-blue-100 text-blue-700"
                    : "bg-green-100 text-green-700"
                }`}
              >
                {user.role === "manager" ? "Manager" : "Caregiver"}
              </span>
            </div>
          )}

          <button
            onClick={onReset}
            className="text-sm text-gray-700 hover:text-gray-900 border border-gray-300 rounded-lg px-3 py-1.5 hover:bg-gray-50 transition-colors"
          >
            Reset Demo
          </button>

          {user && onSignOut && (
            <button
              onClick={onSignOut}
              className="text-sm text-gray-500 hover:text-gray-700 transition-colors"
            >
              Sign Out
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
