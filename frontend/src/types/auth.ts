export type UserRole = 'visitante' | 'prestador' | 'admin';

export interface ProviderProfile {
  id: string;
  nombre_comercial: string;
  ruc_o_documento: string | null;
  telefono_contacto: string | null;
  email_contacto: string | null;
  distrito: string;
  direccion_referencia: string | null;
  descripcion: string | null;
  consentimiento_publicacion: boolean;
  fecha_consentimiento: string | null;
  es_dato_de_prueba: boolean;
}

export interface User {
  id: string;
  nombre_completo: string;
  email: string;
  rol: UserRole;
  activo: boolean;
  creado_en: string;
  prestador: ProviderProfile | null;
}

export interface TokenResponse {
  access_token: string;
  token_type: 'bearer';
  user: User;
}

export interface RegisterPayload {
  nombre_completo: string;
  email: string;
  password: string;
  rol: 'visitante' | 'prestador';
  nombre_comercial?: string;
  ruc_o_documento?: string;
  telefono_contacto?: string;
  email_contacto?: string;
  distrito?: string;
  direccion_referencia?: string;
  descripcion?: string;
  consentimiento_publicacion: boolean;
}

export interface LoginPayload {
  email: string;
  password: string;
}
