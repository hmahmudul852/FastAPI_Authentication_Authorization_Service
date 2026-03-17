// Shared auth-related TypeScript types used across the frontend.

export type RoleName = 'user' | 'admin' | string;

export interface Role {
  id: number;
  name: RoleName;
  description?: string | null;
}

export interface User {
  id: string;
  email: string;
  is_active: boolean;
  roles: Role[];
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
}

