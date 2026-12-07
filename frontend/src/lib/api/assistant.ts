import type { AIChatRequest, AIChatResponse } from '../../types/assistant';
import { apiClient } from './client';

export const assistantApi = {
  chat: (payload: AIChatRequest) => apiClient.post<AIChatResponse>('/ai/chat', payload),
};
