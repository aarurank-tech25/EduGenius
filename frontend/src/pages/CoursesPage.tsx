import React, { useEffect, useState } from "react";
import { CheckCircle2, ExternalLink, PlayCircle } from "lucide-react";
import { apiClient } from "../api/client";
import { Course, Enrollment } from "../types";

export const CoursesPage: React.FC = () => {
  const [courses, setCourses] = useState<Course[]>([]);
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<Course | null>(null);
  const [levelFilter, setLevelFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  const loadCourses = async () => {
    setLoading(true);
    try {
      const [cRes, eRes] = await Promise.all([
        apiClient.get<Course[]>("/courses", { params: levelFilter ? { level: levelFilter } : {} }),
        apiClient.get<Enrollment[]>("/courses/my-enrollments"),
      ]);
      setCourses(cRes.data);
      setEnrollments(eRes.data);
      if (selectedCourse) {
        const updated = cRes.data.find((c) => c.id === selectedCourse.id);
        if (updated) setSelectedCourse(updated);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCourses();
  }, [levelFilter]);

  const enrolledMap = new Map(enrollments.map((e) => [e.course_id, e]));

  const handleEnroll = async (courseId: number) => {
    await apiClient.post(`/courses/${courseId}/enroll`);
    setMessage("Enrolled successfully!");
    await loadCourses();
  };

  const handleCompleteLesson = async (lessonId: number) => {
    const { data } = await apiClient.post<{ course_progress_percent: number }>(`/courses/lessons/${lessonId}/complete`);
    setMessage(`Lesson marked complete. Course progress: ${data.course_progress_percent}%`);
    await loadCourses();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Courses & Lessons</h1>
          <p className="text-sm text-slate-500 mt-1">Explore structured courses and track lesson completion.</p>
        </div>
        <select
          value={levelFilter}
          onChange={(e) => setLevelFilter(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
        >
          <option value="">All Levels</option>
          <option value="beginner">Beginner</option>
          <option value="intermediate">Intermediate</option>
          <option value="advanced">Advanced</option>
        </select>
      </div>

      {message && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-emerald-800">
          {message}
        </div>
      )}

      {loading ? (
        <div className="text-sm text-slate-500 py-10 text-center">Loading courses...</div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-1 space-y-3">
            {courses.map((course) => {
              const enrollment = enrolledMap.get(course.id);
              const isSelected = selectedCourse?.id === course.id;
              return (
                <div
                  key={course.id}
                  onClick={() => setSelectedCourse(course)}
                  className={`p-4 rounded-xl border cursor-pointer transition-colors ${
                    isSelected ? "bg-brand-50 border-brand-500" : "bg-white border-slate-200 hover:border-slate-300"
                  }`}
                >
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="font-medium text-brand-700">{course.category}</span>
                    <span className="capitalize text-slate-500">{course.level}</span>
                  </div>
                  <h3 className="font-semibold text-slate-900 text-sm">{course.title}</h3>
                  {enrollment && (
                    <div className="mt-2">
                      <div className="flex justify-between text-xs text-slate-500 mb-1">
                        <span>Progress</span>
                        <span>{enrollment.progress_percent}%</span>
                      </div>
                      <div className="w-full bg-slate-200 rounded-full h-1.5">
                        <div
                          className="bg-emerald-600 h-1.5 rounded-full"
                          style={{ width: `${enrollment.progress_percent}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          <div className="lg:col-span-2">
            {!selectedCourse ? (
              <div className="bg-white p-10 rounded-xl border border-slate-200 text-center text-sm text-slate-500">
                Select a course on the left to view modules and lessons.
              </div>
            ) : (
              <div className="bg-white p-6 rounded-xl border border-slate-200 space-y-6">
                <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                  <div>
                    <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700 capitalize">
                      {selectedCourse.level} • {selectedCourse.estimated_hours} hrs
                    </span>
                    <h2 className="text-xl font-bold text-slate-900 mt-2">{selectedCourse.title}</h2>
                    <p className="text-sm text-slate-600 mt-1">{selectedCourse.description}</p>
                  </div>
                  {!enrolledMap.has(selectedCourse.id) && (
                    <button
                      type="button"
                      onClick={() => handleEnroll(selectedCourse.id)}
                      className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium rounded-lg shrink-0"
                    >
                      Enroll Now
                    </button>
                  )}
                </div>

                <div className="space-y-4">
                  {selectedCourse.modules.map((mod) => (
                    <div key={mod.id} className="border border-slate-200 rounded-lg overflow-hidden">
                      <div className="bg-slate-50 px-4 py-3 border-b border-slate-200">
                        <h3 className="font-semibold text-sm text-slate-900">{mod.title}</h3>
                        {mod.description && <p className="text-xs text-slate-500 mt-0.5">{mod.description}</p>}
                      </div>
                      <div className="divide-y divide-slate-200">
                        {mod.lessons.map((lesson) => (
                          <div key={lesson.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                            <div>
                              <h4 className="font-medium text-sm text-slate-900">{lesson.title}</h4>
                              <p className="text-xs text-slate-600 mt-1">{lesson.content}</p>
                              <div className="flex items-center gap-4 mt-2 text-xs">
                                {lesson.video_url && (
                                  <a
                                    href={lesson.video_url}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="inline-flex items-center gap-1 text-brand-600 hover:underline"
                                  >
                                    <PlayCircle className="w-3.5 h-3.5" /> Video
                                  </a>
                                )}
                                {lesson.resource_url && (
                                  <a
                                    href={lesson.resource_url}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="inline-flex items-center gap-1 text-slate-600 hover:underline"
                                  >
                                    <ExternalLink className="w-3.5 h-3.5" /> Docs
                                  </a>
                                )}
                              </div>
                            </div>
                            {enrolledMap.has(selectedCourse.id) && (
                              <button
                                type="button"
                                onClick={() => handleCompleteLesson(lesson.id)}
                                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg border border-emerald-600 text-emerald-700 hover:bg-emerald-50 shrink-0"
                              >
                                <CheckCircle2 className="w-3.5 h-3.5" /> Mark Complete
                              </button>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
