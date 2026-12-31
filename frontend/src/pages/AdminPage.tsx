import React, { useEffect, useState } from "react";
import { apiClient } from "../api/client";
import { User } from "../types";

export const AdminPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [analytics, setAnalytics] = useState<Record<string, number>>({});

  const loadData = async () => {
    const [uRes, aRes] = await Promise.all([
      apiClient.get<User[]>("/admin/users"),
      apiClient.get<Record<string, number>>("/admin/analytics"),
    ]);
    setUsers(uRes.data);
    setAnalytics(aRes.data);
  };

  useEffect(() => {
    loadData();
  }, []);

  const toggleActive = async (userId: number) => {
    await apiClient.patch(`/admin/users/${userId}/toggle-active`);
    await loadData();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Admin Console</h1>
        <p className="text-sm text-slate-500 mt-1">Platform-wide analytics and user management.</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
        {Object.entries(analytics).map(([key, val]) => (
          <div key={key} className="bg-white p-5 rounded-xl border border-slate-200">
            <p className="text-xs font-medium text-slate-500 capitalize">{key.replace(/_/g, " ")}</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{val}</p>
          </div>
        ))}
      </div>

      <div className="bg-white p-6 rounded-xl border border-slate-200">
        <h2 className="text-base font-semibold text-slate-900 mb-3">Users</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="text-xs text-slate-500 border-b border-slate-200">
              <tr>
                <th className="py-2">Name</th>
                <th className="py-2">Email</th>
                <th className="py-2">Role</th>
                <th className="py-2">Status</th>
                <th className="py-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-2.5 font-medium text-slate-900">{u.full_name}</td>
                  <td className="py-2.5 text-slate-600">{u.email}</td>
                  <td className="py-2.5 capitalize">{u.role}</td>
                  <td className="py-2.5">{u.is_active ? "Active" : "Inactive"}</td>
                  <td className="py-2.5">
                    <button
                      type="button"
                      onClick={() => toggleActive(u.id)}
                      className="text-xs font-medium text-brand-600 hover:underline"
                    >
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
