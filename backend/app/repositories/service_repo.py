import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.service import Servicio


class ServiceRepository:
    """Repositorio exclusivo de acceso a datos para servicios locales."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_services(
        self,
        *,
        categoria: str | None = None,
        distrito: str | None = None,
        destino_id: uuid.UUID | None = None,
        prestador_id: uuid.UUID | None = None,
        q: str | None = None,
        include_unpublished: bool = False,
        page: int = 1,
        page_size: int = 12,
    ) -> tuple[list[Servicio], int]:
        stmt = select(Servicio).options(selectinload(Servicio.prestador))

        if not include_unpublished:
            stmt = stmt.where(Servicio.publicado.is_(True))
        if categoria:
            stmt = stmt.where(func.lower(Servicio.categoria) == categoria.strip().lower())
        if distrito:
            stmt = stmt.where(func.lower(Servicio.distrito) == distrito.strip().lower())
        if destino_id is not None:
            stmt = stmt.where(Servicio.destino_id == destino_id)
        if prestador_id is not None:
            stmt = stmt.where(Servicio.prestador_id == prestador_id)
        if q and q.strip():
            term = q.strip()
            pattern = f"%{term}%"
            ts_vector = func.to_tsvector(
                "spanish",
                func.coalesce(Servicio.nombre, "") + " " + func.coalesce(Servicio.descripcion, ""),
            )
            stmt = stmt.where(
                or_(
                    Servicio.nombre.ilike(pattern),
                    Servicio.descripcion.ilike(pattern),
                    Servicio.distrito.ilike(pattern),
                    ts_vector.op("@@")(func.plainto_tsquery("spanish", term)),
                )
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        offset = (page - 1) * page_size
        items = list(
            self.db.scalars(
                stmt.order_by(Servicio.creado_en.desc()).offset(offset).limit(page_size)
            ).all()
        )
        return items, total

    def get_by_id(self, service_id: uuid.UUID) -> Servicio | None:
        stmt = (
            select(Servicio)
            .options(selectinload(Servicio.prestador))
            .where(Servicio.id == service_id)
        )
        return self.db.scalar(stmt)

    def get_all_published(self) -> list[Servicio]:
        stmt = (
            select(Servicio)
            .options(selectinload(Servicio.prestador))
            .where(Servicio.publicado.is_(True))
            .order_by(Servicio.nombre.asc())
        )
        return list(self.db.scalars(stmt).all())

    def create(
        self,
        *,
        prestador_id: uuid.UUID,
        destino_id: uuid.UUID | None,
        nombre: str,
        categoria: str,
        distrito: str,
        descripcion: str,
        precio_referencial: Decimal,
        unidad_precio: str,
        horario_referencial: str | None,
        disponibilidad_referencial: str | None,
        imagen_url: str | None,
        fuente: str,
        ultima_actualizacion: datetime,
        publicado: bool,
        consentimiento_contacto_publico: bool,
    ) -> Servicio:
        servicio = Servicio(
            prestador_id=prestador_id,
            destino_id=destino_id,
            nombre=nombre.strip(),
            categoria=categoria,
            distrito=distrito.strip(),
            descripcion=descripcion.strip(),
            precio_referencial=precio_referencial,
            unidad_precio=unidad_precio.strip(),
            horario_referencial=horario_referencial.strip() if horario_referencial else None,
            disponibilidad_referencial=(
                disponibilidad_referencial.strip() if disponibilidad_referencial else None
            ),
            imagen_url=imagen_url,
            fuente=fuente.strip(),
            ultima_actualizacion=ultima_actualizacion,
            es_dato_de_prueba=False,
            publicado=publicado,
            consentimiento_contacto_publico=consentimiento_contacto_publico,
        )
        self.db.add(servicio)
        self.db.flush()
        return servicio

    def increment_report(self, servicio: Servicio) -> int:
        servicio.reportes_desactualizacion += 1
        self.db.flush()
        return servicio.reportes_desactualizacion

    def count_published(self) -> int:
        return int(
            self.db.scalar(
                select(func.count()).select_from(Servicio).where(Servicio.publicado.is_(True))
            )
            or 0
        )
