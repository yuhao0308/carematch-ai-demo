"use client";

export function AIExplanation({ explanation }: { explanation: string | null }) {
  if (!explanation) return null;

  return (
    <div className="mt-3 bg-indigo-50 border-l-4 border-indigo-400 rounded-r-lg p-4">
      <p className="text-sm text-gray-700 leading-relaxed">{explanation}</p>
    </div>
  );
}
