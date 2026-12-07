export interface ApiErrorDetail {
  field?: string | null;
  issue: string;
}

export interface ApiErrorBody {
  code: string;
  message: string;
  details: ApiErrorDetail[];
}

export interface ApiErrorEnvelope {
  error: ApiErrorBody;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ReportContentResponse {
  message: string;
  total_reportes: number;
}

export interface MetricsOut {
  total_usuarios: number;
  total_destinos_publicados: number;
  total_servicios_publicados: number;
  total_itinerarios_guardados: number;
  total_consultas_ia: number;
  porcentaje_ia_respaldada_catalogo: number;
}
