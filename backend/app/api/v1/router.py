from fastapi import APIRouter

from app.api.v1 import (
    assistant,
    auth,
    destinations,
    favorites,
    itineraries,
    reviews,
    services,
    system,
)

api_v1_router = APIRouter()
api_v1_router.include_router(system.router)
api_v1_router.include_router(auth.router)
api_v1_router.include_router(destinations.router)
api_v1_router.include_router(services.router)
api_v1_router.include_router(reviews.router)
api_v1_router.include_router(itineraries.router)
api_v1_router.include_router(favorites.router)
api_v1_router.include_router(assistant.router)
