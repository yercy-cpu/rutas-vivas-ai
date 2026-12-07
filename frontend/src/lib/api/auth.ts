import type { LoginPayload, RegisterPayload, TokenResponse, User } from '../../types/auth';
import { apiClient } from './client';

export const authApi = {
  register: (payload: RegisterPayload) =>
    apiClient.post<TokenResponse>('/auth/register', payload, { skipAuth: true }),
  login: (payload: LoginPayload) =>
    apiClient.post<TokenResponse>('/auth/login', payload, { skipAuth: true }),
  me: () => apiClient.get<User>('/auth/me'),
};
