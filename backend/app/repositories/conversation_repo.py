import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.conversation import Conversacion


class ConversationRepository:
    """Repositorio exclusivo de acceso a datos para conversaciones con el asistente IA."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        usuario_id: uuid.UUID,
        mensaje_usuario: str,
        preferencias_extraidas: dict[str, Any],
        respuesta_ia: str,
        requiere_aclaracion: bool,
        referencias_catalogo: list[dict[str, Any]],
        advertencias: list[str],
        respaldada_por_catalogo: bool,
        uso_fallback: bool,
    ) -> Conversacion:
        conv = Conversacion(
            usuario_id=usuario_id,
            mensaje_usuario=mensaje_usuario,
            preferencias_extraidas=preferencias_extraidas,
            respuesta_ia=respuesta_ia,
            requiere_aclaracion=requiere_aclaracion,
            referencias_catalogo=referencias_catalogo,
            advertencias=advertencias,
            respaldada_por_catalogo=respaldada_por_catalogo,
            uso_fallback=uso_fallback,
        )
        self.db.add(conv)
        self.db.flush()
        return conv

    def get_latest_by_user(self, usuario_id: uuid.UUID) -> Conversacion | None:
        stmt = (
            select(Conversacion)
            .where(Conversacion.usuario_id == usuario_id)
            .order_by(Conversacion.creado_en.desc())
            .limit(1)
        )
        return self.db.scalar(stmt)

    def count_all(self) -> int:
        return int(self.db.scalar(select(func.count()).select_from(Conversacion)) or 0)

    def count_grounded(self) -> int:
        return int(
            self.db.scalar(
                select(func.count())
                .select_from(Conversacion)
                .where(Conversacion.respaldada_por_catalogo.is_(True))
            )
            or 0
        )
