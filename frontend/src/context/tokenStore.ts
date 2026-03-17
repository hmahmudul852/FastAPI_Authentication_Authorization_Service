// Simple module-level token store used by Axios interceptors and auth context.
// This keeps the access token in memory only (not in localStorage).

let accessToken: string | null = null;

export const getAccessToken = (): string | null => accessToken;

export const setAccessToken = (token: string | null): void => {
  accessToken = token;
};

export const clearAccessToken = (): void => {
  accessToken = null;
};

