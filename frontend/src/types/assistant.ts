import type { BudgetLevel } from './catalog';
import type { CatalogReference, SuggestedDay } from './itinerary';

export interface ExtractedPreferences {
  dias: number | null;
  tipo_grupo: string | null;
  presupuesto: BudgetLevel | null;
  intereses: string[];
  zona: string | null;
}

export interface AIChatRequest {
  mensaje: string;
  preferencias_previas?: ExtractedPreferences | null;
}

export interface AIChatResponse {
  mensaje: string;
  requiere_aclaracion: boolean;
  itinerario_sugerido: SuggestedDay[];
  referencias: CatalogReference[];
  advertencias: string[];
  generado_por_ia: true;
  preferencias_extraidas?: ExtractedPreferences | null;
  modo_motor?: 'gemini' | 'fallback';
}
