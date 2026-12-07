import type { MetricsOut } from '../../types/api';
import { apiClient } from './client';

export const metricsApi = {
  getMetrics: () => apiClient.get<MetricsOut>('/metrics'),
  getHealth: () =>
    apiClient.get<{ status: string; database: string; llm_mode: string }>('/health'),
};
