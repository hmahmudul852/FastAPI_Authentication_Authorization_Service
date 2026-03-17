// User profile page displaying current authenticated user details.

import { useAuth } from '../hooks/useAuth';

export const ProfilePage = () => {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  return (
    <div className="max-w-xl space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-6">
      <h2 className="text-xl font-semibold text-slate-50">Profile</h2>
      <div className="space-y-2 text-sm">
        <p>
          <span className="font-medium text-slate-300">Email:</span> {user.email}
        </p>
        <p>
          <span className="font-medium text-slate-300">ID:</span> {user.id}
        </p>
        <p>
          <span className="font-medium text-slate-300">Active:</span> {user.is_active ? 'Yes' : 'No'}
        </p>
        <p>
          <span className="font-medium text-slate-300">Roles:</span>{' '}
          {user.roles.map((r) => r.name).join(', ') || 'none'}
        </p>
      </div>
    </div>
  );
};

