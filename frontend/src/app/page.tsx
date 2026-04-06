"use client";

import { useState, useEffect } from "react";
import { useMatchEngine } from "@/hooks/useMatchEngine";
import { Header, type ViewTab } from "@/components/Header";
import { ClientProfile } from "@/components/ClientProfile";
import { RequestForm } from "@/components/RequestForm";
import { MatchResults } from "@/components/MatchResults";
import { FollowUpChat } from "@/components/FollowUpChat";
import { CalendarView } from "@/components/CalendarView";
import { LoginPage } from "@/components/LoginPage";
import type { DemoUser } from "@/types";

export default function Home() {
  const {
    clients,
    caregivers,
    events,
    updateEvent,
    matches,
    processingTime,
    qaThread,
    loading,
    queryLoading,
    seedLoading,
    error,
    runMatch,
    askFollowUp,
    reset,
  } = useMatchEngine();

  const [user, setUser] = useState<DemoUser | null>(null);
  const [activeView, setActiveView] = useState<ViewTab>("schedule");
  const [selectedClientId, setSelectedClientId] = useState<string>("");
  const selectedClient = clients.find((c) => c.id === selectedClientId) || null;

  useEffect(() => {
    const saved = localStorage.getItem("carematch_demo_user");
    if (saved) {
      try {
        setUser(JSON.parse(saved));
      } catch {
        localStorage.removeItem("carematch_demo_user");
      }
    }
  }, []);

  const handleSignOut = () => {
    localStorage.removeItem("carematch_demo_user");
    setUser(null);
    setActiveView("schedule");
  };

  if (!user) {
    return <LoginPage onLogin={setUser} />;
  }

  if (seedLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-gray-800 text-sm">Loading CareMatch AI...</div>
      </div>
    );
  }

  // Filter events for caregiver role
  const visibleEvents =
    user.role === "caregiver"
      ? events.filter((e) => e.assigned_caregiver_id === user.caregiverId)
      : events;

  return (
    <div className="min-h-screen bg-gray-50">
      <Header
        onReset={reset}
        activeView={activeView}
        onViewChange={setActiveView}
        user={user}
        onSignOut={handleSignOut}
      />

      <main className="max-w-7xl mx-auto px-6 py-8">
        {error && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {activeView === "schedule" ? (
          <CalendarView
            events={visibleEvents}
            clients={clients}
            caregivers={caregivers}
            onEventUpdate={updateEvent}
            userRole={user.role}
          />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Left Panel: Client Selection + Profile + Request Form */}
            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-gray-900 mb-2">
                  Select Client
                </label>
                <select
                  value={selectedClientId}
                  onChange={(e) => setSelectedClientId(e.target.value)}
                  className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm text-gray-900 bg-white focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                >
                  <option value="">Choose a client...</option>
                  {clients.map((client) => (
                    <option key={client.id} value={client.id}>
                      {client.name} — {client.neighborhood} ({client.required_care_level})
                    </option>
                  ))}
                </select>
              </div>

              {selectedClient && (
                <>
                  <ClientProfile client={selectedClient} />
                  <RequestForm
                    client={selectedClient}
                    onSubmit={runMatch}
                    loading={loading}
                  />
                </>
              )}
            </div>

            {/* Right Panel: Match Results + Follow-Up Chat */}
            <div className="space-y-6">
              <MatchResults
                matches={matches}
                processingTime={processingTime}
                loading={loading}
              />

              {matches.length > 0 && (
                <FollowUpChat
                  qaThread={qaThread}
                  onAsk={askFollowUp}
                  loading={queryLoading}
                  disabled={matches.length === 0}
                  matches={matches}
                />
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
