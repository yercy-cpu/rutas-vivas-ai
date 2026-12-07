import uuid
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.itinerary import Itinerario, ItinerarioDetalle


class ItineraryRepository:
    """Repositorio exclusivo de acceso a datos para itinerarios."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def count_all(self) -> int:
        return int(self.db.scalar(select(func.count()).select_from(Itinerario)) or 0)

    def create(
        self,
        *,
        usuario_id: uuid.UUID,
        titulo: str,
        dias: int,
        presupuesto: str,
        intereses: list[str],
        zona_preferida: str | None,
        notas_generales: str | None,
        generado_por_ia: bool,
        advertencias: list[str],
        detalles_data: list[dict[str, Any]],
    ) -> Itinerario:
        itinerario = Itinerario(
            usuario_id=usuario_id,
            titulo=titulo.strip(),
            dias=dias,
            presupuesto=presupuesto,
            intereses=intereses,
            zona_preferida=zona_preferida.strip() if zona_preferida else None,
            notas_generales=notas_generales.strip() if notas_generales else None,
            generado_por_ia=generado_por_ia,
            advertencias=advertencias,
        )
        for item in detalles_data:
            itinerario.detalles.append(ItinerarioDetalle(**item))

        self.db.add(itinerario)
        self.db.flush()
        return itinerario

    def list_by_user(self, user_id: uuid.UUID) -> list[Itinerario]:
        stmt = (
            select(Itinerario)
            .options(
                selectinload(Itinerario.detalles).selectinload(ItinerarioDetalle.destino),
                selectinload(Itinerario.detalles).selectinload(ItinerarioDetalle.servicio),
            )
            .where(Itinerario.usuario_id == user_id)
            .order_by(Itinerario.creado_en.desc())
        )
        return list(self.db.scalars(stmt).all())

    def get_by_id(self, itinerary_id: uuid.UUID) -> Itinerario | None:
        stmt = (
            select(Itinerario)
            .options(
                selectinload(Itinerario.detalles).selectinload(ItinerarioDetalle.destino),
                selectinload(Itinerario.detalles).selectinload(ItinerarioDetalle.servicio),
            )
            .where(Itinerario.id == itinerary_id)
        )
        return self.db.scalar(stmt)
