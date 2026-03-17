// Reusable labeled text input component for forms.

import type { InputHTMLAttributes } from 'react';

interface TextInputProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
}

export const TextInput = ({ label, error, ...rest }: TextInputProps) => {
  return (
    <label className="mb-4 block text-left text-sm">
      <span className="mb-1 block font-medium text-slate-200">{label}</span>
      <input
        className="w-full rounded-md border border-slate-700 bg-slate-900 px-3 py-2 text-sm text-slate-100 outline-none ring-0 focus:border-indigo-400 focus:ring-2 focus:ring-indigo-500/40"
        {...rest}
      />
      {error && <span className="mt-1 block text-xs text-red-400">{error}</span>}
    </label>
  );
};

