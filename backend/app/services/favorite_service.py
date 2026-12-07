import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models.favorite import Favorito
from app.models.user import Usuario
from app.repositories.destination_repo import DestinationRepository
from app.repositories.favorite_repo import FavoriteRepository
from app.repositories.service_repo import ServiceRepository
from app.schemas.common import MessageResponse
from app.schemas.favorite import FavoriteCreateRequest, FavoriteListOut, FavoriteOut


class FavoriteService:
    """Lógica de negocio para destinos y servicios guardados como favoritos."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = FavoriteRepository(db)
        self.dest_repo = DestinationRepository(db)
        self.service_repo = ServiceRepository(db)

    def list_favorites(self, current_user: Usuario) -> FavoriteListOut:
        favs = self.repo.list_by_user(current_user.id)
        items = [self._to_favorite_out(f) for f in favs]
        return FavoriteListOut(items=items, total=len(items))

    def add_favorite(
        self, current_user: Usuario, payload: FavoriteCreateRequest
    ) -> FavoriteOut:
        if payload.tipo_item == "destino":
            assert payload.destino_id is not None
            if self.dest_repo.get_by_id(payload.destino_id) is None:
                raise NotFoundError("Destino turístico no encontrado.")
        else:
            assert payload.servicio_id is not None
            srv = self.service_repo.get_by_id(payload.servicio_id)
            if srv is None or not srv.publicado:
                raise NotFoundError("Servicio turístico no encontrado.")

        existing = self.repo.find_existing(
            user_id=current_user.id,
            tipo_item=payload.tipo_item,
            destino_id=payload.destino_id,
            servicio_id=payload.servicio_id,
        )
        if existing is not None:
            raise ConflictError("Este elemento ya se encuentra guardado en tus favoritos.")

        created = self.repo.create(
            user_id=current_user.id,
            tipo_item=payload.tipo_item,
            destino_id=payload.destino_id,
            servicio_id=payload.servicio_id,
        )
        self.db.commit()
        fresh = self.repo.get_by_id(created.id)
        assert fresh is not None
        return self._to_favorite_out(fresh)

    def remove_favorite(
        self, favorite_id: uuid.UUID, current_user: Usuario
    ) -> MessageResponse:
        fav = self.repo.get_by_id(favorite_id)
        if fav is None:
            raise NotFoundError("Favorito no encontrado.")
        if current_user.rol != "admin" and fav.usuario_id != current_user.id:
            raise ForbiddenError("No puedes eliminar un favorito de otro usuario.")
        self.repo.delete(fav)
        self.db.commit()
        return MessageResponse(message="Elemento eliminado de favoritos.")

    @staticmethod
    def _to_favorite_out(fav: Favorito) -> FavoriteOut:
        if fav.tipo_item == "destino" and fav.destino is not None:
            min_p = fav.destino.precio_referencial_min
            max_p = fav.destino.precio_referencial_max
            price_txt = (
                f"S/ {min_p:.0f} - S/ {max_p:.0f} (referencial)"
                if min_p is not None and max_p is not None
                else "Tarifa referencial por confirmar"
            )
            return FavoriteOut(
                id=fav.id,
                tipo_item="destino",
                destino_id=fav.destino_id,
                servicio_id=None,
                nombre_item=fav.destino.nombre,
                distrito=fav.destino.distrito,
                categoria=fav.destino.categoria,
                imagen_url=fav.destino.imagen_url,
                precio_referencial_texto=price_txt,
                es_dato_de_prueba=fav.destino.es_dato_de_prueba,
                creado_en=fav.creado_en,
            )

        assert fav.servicio is not None
        price_txt = (
            f"S/ {fav.servicio.precio_referencial:.0f} {fav.servicio.unidad_precio} (referencial)"
            if fav.servicio.precio_referencial is not None
            else "Tarifa referencial por confirmar"
        )
        return FavoriteOut(
            id=fav.id,
            tipo_item="servicio",
            destino_id=None,
            servicio_id=fav.servicio_id,
            nombre_item=fav.servicio.nombre,
            distrito=fav.servicio.distrito,
            categoria=fav.servicio.categoria,
            imagen_url=fav.servicio.imagen_url,
            precio_referencial_texto=price_txt,
            es_dato_de_prueba=fav.servicio.es_dato_de_prueba,
            creado_en=fav.creado_en,
        )
