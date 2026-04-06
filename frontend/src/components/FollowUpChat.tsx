"use client";

import { useState, useRef, useEffect } from "react";
import type { MatchResult } from "@/types";

interface QAEntry {
  question: string;
  answer: string;
}

interface FollowUpChatProps {
  qaThread: QAEntry[];
  onAsk: (question: string) => void;
  loading: boolean;
  disabled: boolean;
  matches: MatchResult[];
}

interface FAQCategory {
  id: string;
  label: string;
  icon: string;
  questions: string[];
}

function getFAQCategories(matches: MatchResult[]): FAQCategory[] {
  const topName = matches[0]?.caregiver.name ?? "this caregiver";
  const otherNames = matches.slice(1).map((m) => m.caregiver.name);

  return [
    {
      id: "why",
      label: "Why This Match",
      icon: "\u2753",
      questions: [
        `Why was ${topName} ranked #1?`,
        `What makes ${topName} better than the other candidates?`,
        ...(otherNames.length > 0
          ? [`Why wasn't ${otherNames[0]} chosen as the top match?`]
          : []),
      ],
    },
    {
      id: "qualifications",
      label: "Qualifications",
      icon: "\uD83C\uDF93",
      questions: [
        `What certifications does ${topName} hold?`,
        `Does ${topName} have experience with dementia care?`,
        `Are all matched caregivers qualified for this care level?`,
      ],
    },
    {
      id: "logistics",
      label: "Logistics",
      icon: "\uD83D\uDCCD",
      questions: [
        `How far is ${topName} from the client?`,
        `What is ${topName}'s availability like?`,
        `Which candidate lives closest to the client?`,
      ],
    },
    {
      id: "history",
      label: "Care History",
      icon: "\uD83D\uDD04",
      questions: [
        `Has ${topName} worked with this client before?`,
        `How does continuity of care affect the ranking?`,
        `Are any of the matched caregivers returning caregivers?`,
      ],
    },
  ];
}

function TypingIndicator() {
  return (
    <div className="flex items-start gap-2.5 max-w-[85%]">
      <div className="w-7 h-7 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
        <span className="text-xs">AI</span>
      </div>
      <div className="bg-gray-100 rounded-2xl rounded-tl-sm px-4 py-3">
        <div className="flex gap-1">
          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
          <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
        </div>
      </div>
    </div>
  );
}

export function FollowUpChat({ qaThread, onAsk, loading, disabled, matches }: FollowUpChatProps) {
  const [input, setInput] = useState("");
  const [activeCategory, setActiveCategory] = useState<string | null>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const faqCategories = getFAQCategories(matches);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [qaThread, loading]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading || disabled) return;
    onAsk(input.trim());
    setInput("");
    setActiveCategory(null);
  };

  const handleFAQClick = (question: string) => {
    setInput(question);
    setActiveCategory(null);
    inputRef.current?.focus();
  };

  const handleCategoryClick = (categoryId: string) => {
    setActiveCategory(activeCategory === categoryId ? null : categoryId);
  };

  const activeQuestions = faqCategories.find((c) => c.id === activeCategory)?.questions ?? [];

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col overflow-hidden">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-100 flex items-center gap-2">
        <div className="w-6 h-6 rounded-full bg-indigo-100 flex items-center justify-center">
          <span className="text-[10px] font-bold text-indigo-600">AI</span>
        </div>
        <h4 className="text-sm font-semibold text-gray-900">Ask About This Match</h4>
      </div>

      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4 max-h-80 min-h-[120px]">
        {qaThread.length === 0 && !loading && (
          <div className="text-center py-6">
            <p className="text-sm text-gray-600 mb-1">No questions yet</p>
            <p className="text-xs text-gray-600">Pick a topic below or type your own question</p>
          </div>
        )}

        {qaThread.map((entry, i) => (
          <div key={i} className="space-y-3">
            {/* User message */}
            <div className="flex justify-end">
              <div className="bg-indigo-600 text-white rounded-2xl rounded-br-sm px-4 py-2.5 max-w-[85%]">
                <p className="text-sm">{entry.question}</p>
              </div>
            </div>
            {/* AI response */}
            <div className="flex items-start gap-2.5 max-w-[85%]">
              <div className="w-7 h-7 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
                <span className="text-[10px] font-bold text-indigo-600">AI</span>
              </div>
              <div className="bg-gray-100 rounded-2xl rounded-tl-sm px-4 py-3">
                <p className="text-sm text-gray-800 leading-relaxed">{entry.answer}</p>
              </div>
            </div>
          </div>
        ))}

        {loading && <TypingIndicator />}
        <div ref={chatEndRef} />
      </div>

      {/* FAQ Categories */}
      <div className="px-4 pb-2">
        {/* Category pills */}
        <div className="flex gap-1.5 overflow-x-auto pb-2 scrollbar-hide">
          {faqCategories.map((cat) => (
            <button
              key={cat.id}
              onClick={() => handleCategoryClick(cat.id)}
              disabled={loading}
              className={`flex items-center gap-1 px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-all border ${
                activeCategory === cat.id
                  ? "bg-indigo-50 border-indigo-300 text-indigo-700"
                  : "bg-gray-50 border-gray-200 text-gray-800 hover:bg-gray-100 hover:border-gray-300"
              } disabled:opacity-50`}
            >
              <span>{cat.icon}</span>
              <span>{cat.label}</span>
            </button>
          ))}
        </div>

        {/* Expandable FAQ questions */}
        <div
          className={`overflow-hidden transition-all duration-200 ease-in-out ${
            activeCategory ? "max-h-40 opacity-100 mt-1 mb-1" : "max-h-0 opacity-0"
          }`}
        >
          <div className="flex flex-col gap-1">
            {activeQuestions.map((q, i) => (
              <button
                key={i}
                onClick={() => handleFAQClick(q)}
                disabled={loading}
                className="text-left text-xs text-gray-800 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg px-3 py-2 transition-colors border border-transparent hover:border-indigo-200 disabled:opacity-50"
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Input */}
      <div className="px-4 pb-4">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={disabled ? "Generate a match first..." : "Type a question..."}
            disabled={disabled || loading}
            className="flex-1 border border-gray-300 rounded-full px-4 py-2.5 text-sm text-gray-900 placeholder:text-gray-500 focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 focus:outline-none disabled:bg-gray-50 disabled:text-gray-400"
          />
          <button
            type="submit"
            disabled={disabled || loading || !input.trim()}
            className="bg-indigo-600 text-white rounded-full w-10 h-10 flex items-center justify-center hover:bg-indigo-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors flex-shrink-0"
          >
            {loading ? (
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
            ) : (
              <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path strokeLinecap="round" strokeLinejoin="round" d="M5 12h14M12 5l7 7-7 7" />
              </svg>
            )}
          </button>
        </form>
      </div>
    </div>
  );
}
