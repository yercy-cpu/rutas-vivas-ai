import type { CatalogReference, SuggestedDay } from './itinerary';

export interface AIChatRequest {
  mensaje: string;
}

export interface AIChatResponse {
  mensaje: string;
  requiere_aclaracion: boolean;
  itinerario_sugerido: SuggestedDay[];
  referencias: CatalogReference[];
  advertencias: string[];
  generado_por_ia: true;
}
