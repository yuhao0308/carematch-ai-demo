"use client";

const DUMMY_FREELANCERS = [
  {
    id: "fl_001",
    name: "James Okafor",
    certifications: ["HHA_CERTIFIED", "CPR", "DEMENTIA_SPECIALIST"],
    languages: ["English"],
    rating: 4.7,
    hourlyRate: 28,
    neighborhood: "Harlem",
  },
  {
    id: "fl_002",
    name: "Priya Sharma",
    certifications: ["PCA_CERTIFIED", "CPR"],
    languages: ["English", "Hindi"],
    rating: 4.5,
    hourlyRate: 24,
    neighborhood: "Chelsea",
  },
  {
    id: "fl_003",
    name: "Elena Volkov",
    certifications: ["HHA_CERTIFIED", "HOYER_LIFT_TRAINED"],
    languages: ["English", "Russian"],
    rating: 4.8,
    hourlyRate: 32,
    neighborhood: "Upper West Side",
  },
];

interface FreelancerPanelProps {
  onClose: () => void;
}

export function FreelancerPanel({ onClose }: FreelancerPanelProps) {
  const handleRequest = (name: string) => {
    alert(`Request sent to ${name}! (Demo placeholder)`);
  };

  return (
    <div className="fixed inset-0 z-[60] flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/40" onClick={onClose} />
      <div className="relative bg-white rounded-xl shadow-2xl max-w-lg w-full max-h-[80vh] overflow-y-auto">
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 rounded-t-xl flex items-center justify-between">
          <div>
            <h2 className="text-lg font-bold text-gray-900">
              Freelancer Marketplace
            </h2>
            <p className="text-xs text-gray-500 mt-0.5">
              Browse available freelance caregivers
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 text-xl leading-none p-1"
          >
            &times;
          </button>
        </div>

        <div className="px-6 py-4 space-y-3">
          {DUMMY_FREELANCERS.map((fl) => (
            <div
              key={fl.id}
              className="border border-gray-200 rounded-lg p-4 hover:border-indigo-200 transition-colors"
            >
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-semibold text-gray-900">{fl.name}</p>
                  <p className="text-xs text-gray-500">
                    {fl.neighborhood} &middot; Rating: {fl.rating}/5.0
                  </p>
                </div>
                <p className="text-lg font-bold text-gray-900">
                  ${fl.hourlyRate}
                  <span className="text-xs font-normal text-gray-500">/hr</span>
                </p>
              </div>

              <div className="mt-2 flex flex-wrap gap-1">
                {fl.certifications.map((cert) => (
                  <span
                    key={cert}
                    className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-50 text-indigo-700"
                  >
                    {cert.replace(/_/g, " ")}
                  </span>
                ))}
              </div>

              <p className="mt-1 text-xs text-gray-500">
                Languages: {fl.languages.join(", ")}
              </p>

              <div className="mt-3 flex justify-end">
                <button
                  onClick={() => handleRequest(fl.name)}
                  className="text-sm font-medium px-4 py-1.5 rounded-lg bg-amber-600 text-white hover:bg-amber-700 transition-colors"
                >
                  Request Freelancer
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
