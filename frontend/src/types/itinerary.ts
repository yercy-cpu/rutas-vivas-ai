import type { BudgetLevel } from './catalog';

export type TimeBlock = 'manana' | 'tarde' | 'noche';

export interface SuggestedActivity {
  orden: number;
  bloque_horario: TimeBlock;
  destino_id: string | null;
  servicio_id: string | null;
  nombre: string;
  tipo: 'destino' | 'servicio';
  distrito: string;
  categoria: string;
  motivo_recomendacion: string;
  precio_referencial: string;
  costo_referencial_estimado: number | string | null;
  horario_referencial: string;
  tiempo_traslado: string;
  traslado_es_estimacion: boolean;
  notas_practicas: string[];
  es_dato_de_prueba: boolean;
}

export interface SuggestedDay {
  dia: number;
  resumen_dia: string;
  actividades: SuggestedActivity[];
}

export interface CatalogReference {
  id: string;
  tipo: 'destino' | 'servicio';
  nombre: string;
  fuente: string;
  es_dato_de_prueba: boolean;
}

export interface RecommendationResult {
  itinerario_sugerido: SuggestedDay[];
  referencias: CatalogReference[];
  advertencias: string[];
  respaldado_por_catalogo: boolean;
}

export interface RecommendationRequest {
  dias: number;
  tipo_grupo?: string | null;
  presupuesto: BudgetLevel;
  intereses: string[];
  zona?: string | null;
}

export interface ItineraryDetailInput {
  dia: number;
  orden: number;
  bloque_horario: TimeBlock;
  destino_id?: string | null;
  servicio_id?: string | null;
  titulo_actividad: string;
  motivo_recomendacion: string;
  tiempo_traslado_texto?: string | null;
  traslado_es_estimacion: boolean;
  costo_referencial_estimado?: number | null;
  notas_practicas: string[];
}

export interface ItineraryCreatePayload {
  titulo: string;
  dias: number;
  presupuesto: BudgetLevel;
  intereses: string[];
  zona_preferida?: string | null;
  notas_generales?: string | null;
  generado_por_ia: boolean;
  advertencias: string[];
  detalles: ItineraryDetailInput[];
}

export interface ItineraryDetailOut {
  id: string;
  dia: number;
  orden: number;
  bloque_horario: TimeBlock;
  destino_id: string | null;
  servicio_id: string | null;
  destino_nombre: string | null;
  destino_imagen_url: string | null;
  servicio_nombre: string | null;
  titulo_actividad: string;
  motivo_recomendacion: string;
  tiempo_traslado_texto: string | null;
  traslado_es_estimacion: boolean;
  costo_referencial_estimado: number | string | null;
  notas_practicas: string[];
}

export interface Itinerary {
  id: string;
  usuario_id: string;
  titulo: string;
  dias: number;
  presupuesto: BudgetLevel;
  intereses: string[];
  zona_preferida: string | null;
  notas_generales: string | null;
  generado_por_ia: boolean;
  advertencias: string[];
  creado_en: string;
  detalles: ItineraryDetailOut[];
}
