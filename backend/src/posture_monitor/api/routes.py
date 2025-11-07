"""Main API router configuration."""

from fastapi import APIRouter
from .v1 import health, agents

api_router = APIRouter()

# Include route modules
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(agents.router, tags=["agents"])

