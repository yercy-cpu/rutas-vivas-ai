import type { ReportContentResponse } from '../../types/api';
import type { ReviewItem, ReviewListResponse } from '../../types/catalog';
import { apiClient } from './client';

export const reviewsApi = {
  listByService: (serviceId: string) =>
    apiClient.get<ReviewListResponse>(`/services/${serviceId}/reviews`),
  create: (serviceId: string, payload: { calificacion: number; comentario: string }) =>
    apiClient.post<ReviewItem>(`/services/${serviceId}/reviews`, payload),
  report: (reviewId: string, payload: { motivo: string }) =>
    apiClient.post<ReportContentResponse>(`/reviews/${reviewId}/report`, payload),
};
