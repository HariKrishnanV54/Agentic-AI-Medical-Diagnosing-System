"""FastAPI route modules."""

from api.routes.pages import router as pages_router
from api.routes.websocket import router as websocket_router
from api.routes.reports import router as reports_router
from api.routes.doctor import router as doctor_router

__all__ = ["pages_router", "websocket_router", "reports_router", "doctor_router"]
