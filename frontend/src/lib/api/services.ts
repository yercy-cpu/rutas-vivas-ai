import type { PaginatedResponse, ReportContentResponse } from '../../types/api';
import type {
  ServiceCreatePayload,
  ServiceItem,
  ServiceUpdatePayload,
} from '../../types/catalog';
import { apiClient } from './client';

export interface ServiceFilters {
  categoria?: string;
  distrito?: string;
  destino_id?: string;
  q?: string;
  mine?: boolean;
  page?: number;
  page_size?: number;
}

export const servicesApi = {
  list: (filters: ServiceFilters = {}) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && String(value).trim() !== '') {
        params.set(key, String(value).trim());
      }
    });
    const qs = params.toString();
    return apiClient.get<PaginatedResponse<ServiceItem>>(`/services${qs ? `?${qs}` : ''}`);
  },
  create: (payload: ServiceCreatePayload) => apiClient.post<ServiceItem>('/services', payload),
  update: (id: string, payload: ServiceUpdatePayload) =>
    apiClient.patch<ServiceItem>(`/services/${id}`, payload),
  report: (id: string, payload: { motivo: string; detalle?: string }) =>
    apiClient.post<ReportContentResponse>(`/services/${id}/report`, payload),
  uploadImage: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return apiClient.post<{ imagen_url: string }>('/services/upload-image', formData);
  },
};
