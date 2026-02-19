"""Объединение всех роутеров API версии 1."""

from fastapi import APIRouter

from app.api.v1.endpoints import activities, buildings, health, organizations

api_router = APIRouter()

api_router.include_router(health.router, prefix="/health", tags=["Здоровье"])
api_router.include_router(buildings.router, prefix="/buildings", tags=["Здания"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["Организации"])
api_router.include_router(activities.router, prefix="/activities", tags=["Деятельности"])
