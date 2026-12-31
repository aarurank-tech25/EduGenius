import React, { useEffect, useState } from "react";
import { apiClient } from "../api/client";

interface StudentRow {
  student_id: number;
  student_name: string;
  student_email: string;
  course_title: string;
  progress_percent: number;
}

export const InstructorPage: React.FC = () => {
  const [students, setStudents] = useState<StudentRow[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [category, setCategory] = useState("Programming");
  const [level, setLevel] = useState("beginner");
  const [tags, setTags] = useState("");
  const [message, setMessage] = useState("");

  const loadStudents = async () => {
    const { data } = await apiClient.get<StudentRow[]>("/admin/instructor/students");
    setStudents(data);
  };

  useEffect(() => {
    loadStudents();
  }, []);

  const handleCreateCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiClient.post("/courses", { title, description, category, level, tags, estimated_hours: 4 });
    setTitle("");
    setDescription("");
    setTags("");
    setMessage("Course created successfully!");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Instructor Studio</h1>
        <p className="text-sm text-slate-500 mt-1">Create courses and monitor student progress.</p>
      </div>

      {message && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-emerald-800">
          {message}
        </div>
      )}

      <form onSubmit={handleCreateCourse} className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-base font-semibold text-slate-900">Create New Course</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <input
            type="text"
            required
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Course Title"
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <input
            type="text"
            required
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            placeholder="Category"
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <select
            value={level}
            onChange={(e) => setLevel(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
          >
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
          <input
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
            placeholder="Tags (comma-separated)"
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
        <textarea
          required
          rows={3}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Course description..."
          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
        />
        <button type="submit" className="px-4 py-2 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium rounded-lg">
          Publish Course
        </button>
      </form>

      <div className="bg-white p-6 rounded-xl border border-slate-200">
        <h2 className="text-base font-semibold text-slate-900 mb-3">Enrolled Students</h2>
        {students.length === 0 ? (
          <p className="text-sm text-slate-500">No students enrolled in your courses yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-slate-500 border-b border-slate-200">
                <tr>
                  <th className="py-2">Student</th>
                  <th className="py-2">Course</th>
                  <th className="py-2">Progress</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {students.map((s, idx) => (
                  <tr key={idx}>
                    <td className="py-2.5 font-medium text-slate-900">{s.student_name}</td>
                    <td className="py-2.5 text-slate-600">{s.course_title}</td>
                    <td className="py-2.5 text-slate-900 font-medium">{s.progress_percent}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
