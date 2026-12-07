export type BudgetLevel = 'bajo' | 'moderado' | 'alto';
export type ServiceCategory = 'guia' | 'hospedaje' | 'restaurante' | 'experiencia' | 'transporte';

export interface RelatedServiceSummary {
  id: string;
  nombre: string;
  categoria: ServiceCategory;
  distrito: string;
  precio_referencial: number | string | null;
  unidad_precio: string;
  es_precio_referencial: boolean;
  horario_referencial: string | null;
  disponibilidad_referencial: string | null;
  imagen_url: string | null;
  nombre_comercial_prestador: string;
  es_dato_de_prueba: boolean;
}

export interface DestinationListItem {
  id: string;
  slug: string;
  nombre: string;
  distrito: string;
  provincia: string;
  categoria: string;
  descripcion_corta: string;
  nivel_presupuesto: BudgetLevel;
  precio_referencial_min: number | string | null;
  precio_referencial_max: number | string | null;
  es_precio_referencial: boolean;
  duracion_sugerida_horas: number;
  imagen_url: string;
  fuente: string;
  ultima_actualizacion: string;
  es_dato_de_prueba: boolean;
  etiquetas: string[];
}

export interface DestinationDetail extends DestinationListItem {
  descripcion: string;
  horario_referencial: string | null;
  disponibilidad_referencial: string | null;
  tiempo_traslado_desde_abancay: string | null;
  traslado_es_estimacion: boolean;
  latitud: number | string | null;
  longitud: number | string | null;
  recomendaciones_practicas: string[];
  reportes_desactualizacion: number;
  advertencias_transparencia: string[];
  servicios_relacionados: RelatedServiceSummary[];
}

export interface PublicProviderSummary {
  id: string;
  nombre_comercial: string;
  distrito: string;
  consentimiento_publicacion: boolean;
  telefono_contacto: string | null;
  email_contacto: string | null;
  direccion_referencia: string | null;
}

export interface ServiceItem {
  id: string;
  prestador_id: string;
  destino_id: string | null;
  nombre: string;
  categoria: ServiceCategory;
  distrito: string;
  descripcion: string;
  precio_referencial: number | string | null;
  unidad_precio: string;
  es_precio_referencial: boolean;
  horario_referencial: string | null;
  disponibilidad_referencial: string | null;
  imagen_url: string | null;
  fuente: string;
  ultima_actualizacion: string;
  es_dato_de_prueba: boolean;
  publicado: boolean;
  consentimiento_contacto_publico: boolean;
  reportes_desactualizacion: number;
  rating_promedio: number | null;
  total_opiniones: number;
  advertencias_transparencia: string[];
  prestador: PublicProviderSummary;
}

export interface ServiceCreatePayload {
  destino_id?: string | null;
  nombre: string;
  categoria: ServiceCategory;
  distrito: string;
  descripcion: string;
  precio_referencial: number;
  unidad_precio: string;
  horario_referencial?: string | null;
  disponibilidad_referencial?: string | null;
  imagen_url?: string | null;
  fuente: string;
  publicado: boolean;
  consentimiento_contacto_publico: boolean;
}

export type ServiceUpdatePayload = Partial<ServiceCreatePayload>;

export interface ReviewItem {
  id: string;
  usuario_id: string;
  servicio_id: string;
  autor_nombre: string;
  calificacion: number;
  comentario: string;
  reportado: boolean;
  total_reportes: number;
  creado_en: string;
}

export interface ReviewListResponse {
  items: ReviewItem[];
  total: number;
  rating_promedio: number | null;
}

export interface FavoriteItem {
  id: string;
  tipo_item: 'destino' | 'servicio';
  destino_id: string | null;
  servicio_id: string | null;
  nombre_item: string;
  distrito: string;
  categoria: string;
  imagen_url: string | null;
  precio_referencial_texto: string | null;
  es_dato_de_prueba: boolean;
  creado_en: string;
}
