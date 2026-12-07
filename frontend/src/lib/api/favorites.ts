import type { FavoriteItem } from '../../types/catalog';
import { apiClient } from './client';

export const favoritesApi = {
  list: () => apiClient.get<{ items: FavoriteItem[]; total: number }>('/favorites'),
  add: (payload: {
    tipo_item: 'destino' | 'servicio';
    destino_id?: string;
    servicio_id?: string;
  }) => apiClient.post<FavoriteItem>('/favorites', payload),
  remove: (id: string) => apiClient.delete<{ message: string }>(`/favorites/${id}`),
};
