// Layout shell used by auth-related pages (login/register) for consistent styling.

import type { ReactNode } from 'react';

interface AuthLayoutProps {
  title: string;
  children: ReactNode;
}

export const AuthLayout = ({ title, children }: AuthLayoutProps) => {
  return (
    <div className="flex min-h-[70vh] items-center justify-center">
      <div className="w-full max-w-md rounded-xl border border-slate-800 bg-slate-900/60 p-8 shadow-xl shadow-slate-950/40">
        <h2 className="mb-6 text-center text-2xl font-semibold text-slate-50">{title}</h2>
        {children}
      </div>
    </div>
  );
};

