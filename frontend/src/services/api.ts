// Axios instance configured for talking to the FastAPI backend.
// - Attaches the in-memory access token to each request.
// - Transparently refreshes the token when it expires.

import axios, { AxiosError } from 'axios';
import type { TokenResponse } from '../types/auth';
import { getAccessToken, setAccessToken, clearAccessToken } from '../context/tokenStore';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true, // send refresh-token cookie
});

api.interceptors.request.use((config) => {
  const token = getAccessToken();
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest: any = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      try {
        const refreshResponse = await api.post<TokenResponse>('/auth/refresh');
        const newToken = refreshResponse.data.access_token;
        setAccessToken(newToken);
        originalRequest.headers = originalRequest.headers ?? {};
        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return api(originalRequest);
      } catch {
        clearAccessToken();
      }
    }

    return Promise.reject(error);
  },
);

