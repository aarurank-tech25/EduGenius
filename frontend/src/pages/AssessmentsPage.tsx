import React, { useEffect, useState } from "react";
import { CheckCircle2, ClipboardCheck } from "lucide-react";
import { apiClient } from "../api/client";
import { Assessment, AssessmentResult } from "../types";

export const AssessmentsPage: React.FC = () => {
  const [assessments, setAssessments] = useState<Assessment[]>([]);
  const [results, setResults] = useState<AssessmentResult[]>([]);
  const [activeAssessment, setActiveAssessment] = useState<Assessment | null>(null);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [latestResult, setLatestResult] = useState<AssessmentResult | null>(null);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    setLoading(true);
    try {
      const [aRes, rRes] = await Promise.all([
        apiClient.get<Assessment[]>("/assessments"),
        apiClient.get<AssessmentResult[]>("/assessments/my-results"),
      ]);
      setAssessments(aRes.data);
      setResults(rRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeAssessment) return;
    const payload = {
      answers: Object.entries(answers).map(([qId, opt]) => ({
        question_id: Number(qId),
        selected_option: opt,
      })),
    };
    const { data } = await apiClient.post<AssessmentResult>(
      `/assessments/${activeAssessment.id}/submit`,
      payload
    );
    setLatestResult(data);
    setActiveAssessment(null);
    setAnswers({});
    await loadData();
  };

  if (loading) return <div className="text-sm text-slate-500 py-10 text-center">Loading assessments...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Assessments & Quizzes</h1>
        <p className="text-sm text-slate-500 mt-1">
          Evaluate your skills to dynamically update your personalized learning path.
        </p>
      </div>

      {latestResult && (
        <div className="p-5 rounded-xl bg-emerald-50 border border-emerald-200 space-y-2">
          <div className="flex items-center gap-2 text-emerald-800 font-semibold">
            <CheckCircle2 className="w-5 h-5" />
            <span>Assessment Completed — Score: {latestResult.score_percent}% ({latestResult.correct_count}/{latestResult.total_questions})</span>
          </div>
          <p className="text-xs text-emerald-700">
            Strong topics: {latestResult.strong_topics || "None"} • Focus areas: {latestResult.weak_topics || "None"}
          </p>
        </div>
      )}

      {activeAssessment ? (
        <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl border border-slate-200 space-y-6">
          <div className="flex items-center justify-between border-b border-slate-200 pb-4">
            <div>
              <h2 className="text-lg font-bold text-slate-900">{activeAssessment.title}</h2>
              <p className="text-xs text-slate-500">{activeAssessment.description}</p>
            </div>
            <button
              type="button"
              onClick={() => setActiveAssessment(null)}
              className="text-sm text-slate-500 hover:text-slate-800"
            >
              Cancel
            </button>
          </div>

          <div className="space-y-6">
            {activeAssessment.questions.map((q, idx) => (
              <div key={q.id} className="space-y-2">
                <p className="text-sm font-medium text-slate-900">
                  {idx + 1}. {q.prompt}{" "}
                  <span className="text-xs text-slate-400 font-normal">({q.topic})</span>
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {(["A", "B", "C", "D"] as const).map((opt) => {
                    const text =
                      opt === "A" ? q.option_a : opt === "B" ? q.option_b : opt === "C" ? q.option_c : q.option_d;
                    return (
                      <label
                        key={opt}
                        className={`flex items-center gap-2.5 p-3 rounded-lg border text-sm cursor-pointer ${
                          answers[q.id] === opt
                            ? "border-brand-600 bg-brand-50 text-brand-900"
                            : "border-slate-200 hover:bg-slate-50"
                        }`}
                      >
                        <input
                          type="radio"
                          name={`q-${q.id}`}
                          value={opt}
                          required
                          checked={answers[q.id] === opt}
                          onChange={() => setAnswers({ ...answers, [q.id]: opt })}
                        />
                        <span>
                          <strong>{opt}.</strong> {text}
                        </span>
                      </label>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>

          <button
            type="submit"
            className="px-5 py-2.5 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium rounded-lg"
          >
            Submit Assessment
          </button>
        </form>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {assessments.map((a) => (
            <div key={a.id} className="bg-white p-5 rounded-xl border border-slate-200 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between text-xs mb-2">
                  <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-medium">{a.topic}</span>
                  {a.is_initial && (
                    <span className="px-2 py-0.5 rounded bg-brand-50 text-brand-700 font-medium">Diagnostic</span>
                  )}
                </div>
                <h3 className="font-semibold text-slate-900">{a.title}</h3>
                <p className="text-xs text-slate-600 mt-1">{a.description}</p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setLatestResult(null);
                  setActiveAssessment(a);
                }}
                className="mt-4 inline-flex items-center justify-center gap-2 px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium rounded-lg"
              >
                <ClipboardCheck className="w-4 h-4" /> Start Assessment ({a.questions.length} Qs)
              </button>
            </div>
          ))}
        </div>
      )}

      {results.length > 0 && (
        <div className="bg-white p-6 rounded-xl border border-slate-200">
          <h2 className="text-base font-semibold text-slate-900 mb-3">Past Results</h2>
          <div className="divide-y divide-slate-200">
            {results.map((r) => (
              <div key={r.id} className="py-3 flex items-center justify-between text-sm">
                <div>
                  <span className="font-medium text-slate-900">Assessment #{r.assessment_id}</span>
                  <p className="text-xs text-slate-500">
                    Weak: {r.weak_topics || "None"} • Strong: {r.strong_topics || "None"}
                  </p>
                </div>
                <span className="font-bold text-brand-700">{r.score_percent}%</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
