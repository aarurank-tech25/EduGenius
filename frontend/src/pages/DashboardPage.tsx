import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Award, BookOpen, Clock, Sparkles, TrendingUp } from "lucide-react";
import { apiClient } from "../api/client";
import { Recommendation, StudentAnalytics } from "../types";

export const DashboardPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<StudentAnalytics | null>(null);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadData = async () => {
      try {
        const [analyticsRes, recsRes] = await Promise.all([
          apiClient.get<StudentAnalytics>("/learning/analytics/student"),
          apiClient.get<Recommendation[]>("/learning/recommendations"),
        ]);
        setAnalytics(analyticsRes.data);
        setRecommendations(recsRes.data);
      } catch {
        setError("Failed to load dashboard data.");
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, []);

  if (loading) {
    return <div className="text-sm text-slate-500 py-12 text-center">Loading your learning dashboard...</div>;
  }

  if (error || !analytics) {
    return <div className="p-4 rounded-lg bg-red-50 text-red-700 text-sm">{error || "Unable to load data."}</div>;
  }

  const kpis = [
    { label: "Enrolled Courses", value: analytics.enrolled_courses, icon: BookOpen },
    { label: "Completed Lessons", value: analytics.completed_lessons, icon: Award },
    { label: "Study Time", value: `${analytics.total_study_minutes} min`, icon: Clock },
    { label: "Avg Assessment", value: `${analytics.average_assessment_score}%`, icon: TrendingUp },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Learning Dashboard</h1>
        <p className="text-sm text-slate-500 mt-1">
          Track your progress, skill mastery, and AI-personalized course recommendations.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <div key={kpi.label} className="bg-white p-5 rounded-xl border border-slate-200 flex items-center gap-4">
              <div className="p-2.5 rounded-lg bg-brand-50 text-brand-600">
                <Icon className="w-5 h-5" />
              </div>
              <div>
                <p className="text-xs font-medium text-slate-500">{kpi.label}</p>
                <p className="text-xl font-bold text-slate-900">{kpi.value}</p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Weak & Strong Topics + Skills */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
          <h2 className="text-base font-semibold text-slate-900">Skill Proficiency</h2>
          {analytics.skills.length === 0 ? (
            <p className="text-sm text-slate-500">
              Complete an{" "}
              <Link to="/assessments" className="text-brand-600 hover:underline">
                assessment
              </Link>{" "}
              to measure your skill proficiency.
            </p>
          ) : (
            <div className="space-y-3">
              {analytics.skills.map((s) => (
                <div key={s.name}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="font-medium text-slate-700">{s.name}</span>
                    <span className="text-slate-500 capitalize">
                      {s.proficiency_score}% ({s.level})
                    </span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2">
                    <div
                      className="bg-brand-600 h-2 rounded-full transition-all"
                      style={{ width: `${Math.min(100, s.proficiency_score)}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
          <h2 className="text-base font-semibold text-slate-900">Topic Strengths & Gaps</h2>
          <div className="space-y-3">
            <div>
              <p className="text-xs font-medium text-slate-500 mb-1.5">Focus Areas (Weak Topics)</p>
              {analytics.weak_topics.length === 0 ? (
                <p className="text-sm text-slate-500">No weak topics detected yet.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {analytics.weak_topics.map((t) => (
                    <span key={t} className="px-2.5 py-1 rounded-full text-xs font-medium bg-amber-50 text-amber-700 border border-amber-200">
                      {t}
                    </span>
                  ))}
                </div>
              )}
            </div>
            <div>
              <p className="text-xs font-medium text-slate-500 mb-1.5">Strong Topics</p>
              {analytics.strong_topics.length === 0 ? (
                <p className="text-sm text-slate-500">Take a quiz to identify your strengths.</p>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {analytics.strong_topics.map((t) => (
                    <span key={t} className="px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-50 text-emerald-700 border border-emerald-200">
                      {t}
                    </span>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* AI Recommendations */}
      <div className="bg-white p-6 rounded-xl border border-slate-200">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-brand-600" />
            <h2 className="text-base font-semibold text-slate-900">Recommended For You</h2>
          </div>
          <Link to="/courses" className="text-sm text-brand-600 hover:underline font-medium">
            Browse all courses
          </Link>
        </div>

        {recommendations.length === 0 ? (
          <p className="text-sm text-slate-500">You are enrolled in all available courses.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {recommendations.map((rec) => (
              <div key={rec.id} className="p-4 rounded-lg border border-slate-200 hover:border-brand-300 transition-colors">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-700 capitalize">
                    {rec.course?.level}
                  </span>
                  <span className="text-xs text-slate-500">Match: {Math.round(rec.score * 100)}%</span>
                </div>
                <h3 className="font-semibold text-slate-900 text-sm mt-1">{rec.course?.title}</h3>
                <p className="text-xs text-slate-600 mt-1">{rec.reason}</p>
                <Link
                  to="/courses"
                  className="inline-block mt-3 text-xs font-medium text-brand-600 hover:underline"
                >
                  View course →
                </Link>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
