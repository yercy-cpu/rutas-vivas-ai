import type {
  Itinerary,
  ItineraryCreatePayload,
  RecommendationRequest,
  RecommendationResult,
} from '../../types/itinerary';
import { apiClient } from './client';

export const itinerariesApi = {
  suggest: (payload: RecommendationRequest) =>
    apiClient.post<RecommendationResult>('/itineraries/suggest', payload),
  create: (payload: ItineraryCreatePayload) => apiClient.post<Itinerary>('/itineraries', payload),
  list: () => apiClient.get<{ items: Itinerary[]; total: number }>('/itineraries'),
  getById: (id: string) => apiClient.get<Itinerary>(`/itineraries/${id}`),
};
