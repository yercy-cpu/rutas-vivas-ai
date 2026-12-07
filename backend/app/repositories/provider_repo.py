import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.provider import Prestador


class ProviderRepository:
    """Repositorio exclusivo de acceso a datos para prestadores locales."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_user_id(self, user_id: uuid.UUID) -> Prestador | None:
        return self.db.scalar(select(Prestador).where(Prestador.usuario_id == user_id))

    def get_by_id(self, provider_id: uuid.UUID) -> Prestador | None:
        return self.db.scalar(select(Prestador).where(Prestador.id == provider_id))

    def create(
        self,
        *,
        usuario_id: uuid.UUID,
        nombre_comercial: str,
        distrito: str,
        ruc_o_documento: str | None = None,
        telefono_contacto: str | None = None,
        email_contacto: str | None = None,
        direccion_referencia: str | None = None,
        descripcion: str | None = None,
        consentimiento_publicacion: bool = False,
        fecha_consentimiento: datetime | None = None,
        es_dato_de_prueba: bool = False,
    ) -> Prestador:
        provider = Prestador(
            usuario_id=usuario_id,
            nombre_comercial=nombre_comercial.strip(),
            ruc_o_documento=ruc_o_documento.strip() if ruc_o_documento else None,
            telefono_contacto=telefono_contacto.strip() if telefono_contacto else None,
            email_contacto=email_contacto.strip().lower() if email_contacto else None,
            distrito=distrito.strip(),
            direccion_referencia=direccion_referencia.strip() if direccion_referencia else None,
            descripcion=descripcion.strip() if descripcion else None,
            consentimiento_publicacion=consentimiento_publicacion,
            fecha_consentimiento=fecha_consentimiento,
            es_dato_de_prueba=es_dato_de_prueba,
        )
        self.db.add(provider)
        self.db.flush()
        return provider
