import React, { useEffect, useState } from "react";
import { RefreshCw } from "lucide-react";
import { apiClient } from "../api/client";
import { LearningPath } from "../types";

export const LearningPathPage: React.FC = () => {
  const [path, setPath] = useState<LearningPath | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const loadPath = async () => {
    setLoading(true);
    try {
      const { data } = await apiClient.get<LearningPath>("/learning/path");
      setPath(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPath();
  }, []);

  const handleRegenerate = async () => {
    setGenerating(true);
    try {
      const { data } = await apiClient.post<LearningPath>("/learning/path/generate");
      setPath(data);
    } finally {
      setGenerating(false);
    }
  };

  const handleStatusChange = async (itemId: number, statusValue: string) => {
    await apiClient.patch(`/learning/path/items/${itemId}`, null, {
      params: { status_value: statusValue },
    });
    await loadPath();
  };

  if (loading) return <div className="text-sm text-slate-500 py-10 text-center">Loading your learning path...</div>;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{path?.title || "Personalized Learning Path"}</h1>
          <p className="text-sm text-slate-500 mt-1">
            Dynamically tailored to your skill gaps, assessment results, and goals.
          </p>
        </div>
        <button
          type="button"
          onClick={handleRegenerate}
          disabled={generating}
          className="inline-flex items-center gap-2 px-4 py-2 bg-brand-600 hover:bg-brand-700 disabled:opacity-50 text-white text-sm font-medium rounded-lg"
        >
          <RefreshCw className={`w-4 h-4 ${generating ? "animate-spin" : ""}`} />
          {generating ? "Updating..." : "Regenerate Path"}
        </button>
      </div>

      <div className="space-y-3">
        {path?.items.map((item, idx) => (
          <div
            key={item.id}
            className="bg-white p-5 rounded-xl border border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
          >
            <div className="flex items-start gap-4">
              <div className="w-8 h-8 rounded-full bg-brand-50 text-brand-700 font-bold text-sm flex items-center justify-center shrink-0">
                {idx + 1}
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold text-slate-900 text-sm">{item.topic}</h3>
                  <span className="text-xs px-2 py-0.5 rounded bg-slate-100 text-slate-700 capitalize">
                    {item.level}
                  </span>
                </div>
                <p className="text-xs text-slate-600 mt-1">{item.reason}</p>
              </div>
            </div>

            <select
              value={item.status}
              onChange={(e) => handleStatusChange(item.id, e.target.value)}
              className="px-3 py-1.5 border border-slate-300 rounded-lg text-xs font-medium bg-white"
            >
              <option value="pending">Pending</option>
              <option value="in_progress">In Progress</option>
              <option value="completed">Completed</option>
            </select>
          </div>
        ))}
      </div>
    </div>
  );
};
