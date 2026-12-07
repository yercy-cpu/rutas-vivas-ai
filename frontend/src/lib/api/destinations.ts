import type { PaginatedResponse, ReportContentResponse } from '../../types/api';
import type { DestinationDetail, DestinationListItem } from '../../types/catalog';
import { apiClient } from './client';

export interface DestinationFilters {
  distrito?: string;
  categoria?: string;
  presupuesto?: string;
  duracion?: number | string;
  q?: string;
  page?: number;
  page_size?: number;
}

export const destinationsApi = {
  list: (filters: DestinationFilters = {}) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && String(value).trim() !== '') {
        params.set(key, String(value).trim());
      }
    });
    const qs = params.toString();
    return apiClient.get<PaginatedResponse<DestinationListItem>>(
      `/destinations${qs ? `?${qs}` : ''}`,
    );
  },
  getById: (id: string) => apiClient.get<DestinationDetail>(`/destinations/${id}`),
  report: (id: string, payload: { motivo: string; detalle?: string }) =>
    apiClient.post<ReportContentResponse>(`/destinations/${id}/report`, payload),
};
