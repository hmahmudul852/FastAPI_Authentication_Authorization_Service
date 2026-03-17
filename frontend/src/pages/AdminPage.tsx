// Admin panel listing all users; only admins should reach this page.

import { useEffect, useState } from 'react';
import { api } from '../services/api';
import type { User } from '../types/auth';

export const AdminPage = () => {
  const [users, setUsers] = useState<User[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const loadUsers = async () => {
      try {
        const response = await api.get<User[]>('/users/');
        setUsers(response.data);
      } catch (err: any) {
        setError(err?.response?.data?.detail ?? 'Failed to load users.');
      }
    };
    loadUsers();
  }, []);

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold text-slate-50">Admin panel</h2>
      {error && <p className="text-sm text-red-400">{error}</p>}
      <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900/60">
        <table className="min-w-full border-collapse text-sm">
          <thead className="bg-slate-900">
            <tr>
              <th className="border-b border-slate-800 px-3 py-2 text-left font-medium text-slate-300">
                Email
              </th>
              <th className="border-b border-slate-800 px-3 py-2 text-left font-medium text-slate-300">
                ID
              </th>
              <th className="border-b border-slate-800 px-3 py-2 text-left font-medium text-slate-300">
                Roles
              </th>
              <th className="border-b border-slate-800 px-3 py-2 text-left font-medium text-slate-300">
                Active
              </th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id} className="odd:bg-slate-900/40 even:bg-slate-900/20">
                <td className="border-b border-slate-800 px-3 py-2 text-slate-100">{u.email}</td>
                <td className="border-b border-slate-800 px-3 py-2 text-slate-400">{u.id}</td>
                <td className="border-b border-slate-800 px-3 py-2 text-slate-200">
                  {u.roles.map((r) => r.name).join(', ') || 'none'}
                </td>
                <td className="border-b border-slate-800 px-3 py-2 text-slate-200">
                  {u.is_active ? 'Yes' : 'No'}
                </td>
              </tr>
            ))}
            {users.length === 0 && !error && (
              <tr>
                <td
                  className="px-3 py-4 text-center text-slate-400"
                  colSpan={4}
                >
                  No users found.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

