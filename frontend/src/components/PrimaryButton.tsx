// Primary button used for main actions such as submit and logout.

import type { ButtonHTMLAttributes } from 'react';

interface PrimaryButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  label: string;
  loading?: boolean;
}

export const PrimaryButton = ({ label, loading = false, ...rest }: PrimaryButtonProps) => {
  return (
    <button
      className="mt-2 inline-flex w-full items-center justify-center rounded-md bg-indigo-500 px-4 py-2 text-sm font-medium text-white shadow-md shadow-indigo-900/40 transition hover:bg-indigo-400 disabled:cursor-not-allowed disabled:opacity-60"
      disabled={loading || rest.disabled}
      {...rest}
    >
      {loading ? 'Please wait...' : label}
    </button>
  );
};

