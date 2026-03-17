// Dashboard page shown after successful login.

import { Link } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

export const DashboardPage = () => {
  const { user, logout } = useAuth();
  const isAdmin = user?.roles?.some((r) => r.name === 'admin');

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold">Welcome, {user?.email}</h2>
          <p className="mt-1 text-sm text-slate-400">
            Roles: {user?.roles.map((r) => r.name).join(', ') || 'none'}
          </p>
        </div>
        <button
          type="button"
          onClick={logout}
          className="rounded-md border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs font-medium text-slate-100 hover:bg-slate-800"
        >
          Logout
        </button>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Link
          to="/profile"
          className="rounded-lg border border-slate-800 bg-slate-900/60 p-4 text-sm hover:border-indigo-400 hover:bg-slate-900"
        >
          <h3 className="font-medium text-slate-100">User profile</h3>
          <p className="mt-1 text-slate-400">View your account details.</p>
        </Link>

        {isAdmin && (
          <Link
            to="/admin"
            className="rounded-lg border border-slate-800 bg-slate-900/60 p-4 text-sm hover:border-indigo-400 hover:bg-slate-900"
          >
            <h3 className="font-medium text-slate-100">Admin panel</h3>
            <p className="mt-1 text-slate-400">Manage and inspect all users.</p>
          </Link>
        )}
      </div>
    </div>
  );
};

