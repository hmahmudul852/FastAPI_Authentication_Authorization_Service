// React context for managing authentication state across the app.
// Stores the current user and access token in memory and exposes helpers.

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';
import type { LoginRequest, RegisterRequest, TokenResponse, User } from '../types/auth';
import { setAccessToken, clearAccessToken, getAccessToken } from './tokenStore';

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  login: (payload: LoginRequest) => Promise<void>;
  register: (payload: RegisterRequest) => Promise<void>;
  logout: () => Promise<void>;
  refreshSession: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const navigate = useNavigate();

  const fetchMe = useCallback(async () => {
    try {
      const response = await api.get<User>('/auth/me');
      setUser(response.data);
    } catch {
      setUser(null);
    }
  }, []);

  const login = useCallback(
    async (payload: LoginRequest) => {
      const response = await api.post<TokenResponse>('/auth/login', payload);
      setAccessToken(response.data.access_token);
      await fetchMe();
      navigate('/dashboard', { replace: true });
    },
    [fetchMe, navigate],
  );

  const register = useCallback(
    async (payload: RegisterRequest) => {
      await api.post<User>('/auth/register', payload);
      await login({ email: payload.email, password: payload.password });
    },
    [login],
  );

  const logout = useCallback(async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      // ignore logout error
    } finally {
      clearAccessToken();
      setUser(null);
      navigate('/login', { replace: true });
    }
  }, [navigate]);

  const refreshSession = useCallback(async () => {
    try {
      const response = await api.post<TokenResponse>('/auth/refresh');
      setAccessToken(response.data.access_token);
      await fetchMe();
    } catch {
      clearAccessToken();
      setUser(null);
    }
  }, [fetchMe]);

  useEffect(() => {
    if (getAccessToken()) {
      fetchMe();
    }
  }, [fetchMe]);

  const value: AuthContextValue = {
    user,
    isAuthenticated: !!user,
    login,
    register,
    logout,
    refreshSession,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuthContext = (): AuthContextValue => {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuthContext must be used within AuthProvider');
  }
  return ctx;
};

