from pydantic import BaseModel


class HealthOut(BaseModel):
    status: str
    database: str
    llm_mode: str


class MetricsOut(BaseModel):
    total_usuarios: int
    total_destinos_publicados: int
    total_servicios_publicados: int
    total_itinerarios_guardados: int
    total_consultas_ia: int
    porcentaje_ia_respaldada_catalogo: float
