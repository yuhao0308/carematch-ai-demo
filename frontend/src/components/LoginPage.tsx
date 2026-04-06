"use client";

import { useState } from "react";
import type { DemoUser } from "@/types";

const DEMO_CREDENTIALS: Record<string, { password: string; user: DemoUser }> = {
  "manager@carematch.com": {
    password: "demo123",
    user: {
      email: "manager@carematch.com",
      name: "Dana Rivera",
      role: "manager",
    },
  },
  "sarah@carematch.com": {
    password: "demo123",
    user: {
      email: "sarah@carematch.com",
      name: "Sarah Jenkins",
      role: "caregiver",
      caregiverId: "cg_001",
    },
  },
  "maria@carematch.com": {
    password: "demo123",
    user: {
      email: "maria@carematch.com",
      name: "Maria Santos",
      role: "caregiver",
      caregiverId: "cg_003",
    },
  },
};

interface LoginPageProps {
  onLogin: (user: DemoUser) => void;
}

export function LoginPage({ onLogin }: LoginPageProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    const entry = DEMO_CREDENTIALS[email.toLowerCase()];
    if (!entry || entry.password !== password) {
      setError("Invalid email or password");
      return;
    }

    if (remember) {
      localStorage.setItem("carematch_demo_user", JSON.stringify(entry.user));
    }

    onLogin(entry.user);
  };

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900">CareMatch AI</h1>
          <p className="text-sm text-gray-600 mt-1">
            Intelligent Caregiver Matching System
          </p>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-6">Sign In</h2>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label
                htmlFor="email"
                className="block text-sm font-medium text-gray-700 mb-1"
              >
                Email
              </label>
              <input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="manager@carematch.com"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                required
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="block text-sm font-medium text-gray-700 mb-1"
              >
                Password
              </label>
              <input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="demo123"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                required
              />
            </div>

            <div className="flex items-center gap-2">
              <input
                id="remember"
                type="checkbox"
                checked={remember}
                onChange={(e) => setRemember(e.target.checked)}
                className="h-4 w-4 rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
              />
              <label htmlFor="remember" className="text-sm text-gray-600">
                Remember me
              </label>
            </div>

            {error && (
              <p className="text-sm text-red-600">{error}</p>
            )}

            <button
              type="submit"
              className="w-full bg-indigo-600 text-white text-sm font-medium rounded-lg px-4 py-2.5 hover:bg-indigo-700 transition-colors"
            >
              Sign In
            </button>
          </form>
        </div>

        <div className="mt-4 bg-gray-100 rounded-lg p-3 text-xs text-gray-500">
          <p className="font-medium text-gray-600 mb-1">Demo Credentials</p>
          <p>Manager: manager@carematch.com / demo123</p>
          <p>Caregiver: sarah@carematch.com / demo123</p>
        </div>
      </div>
    </div>
  );
}
