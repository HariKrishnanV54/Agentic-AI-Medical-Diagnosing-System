"""API package: route modules and router aggregation."""

from api.routes import pages_router, websocket_router, reports_router, doctor_router

__all__ = ["pages_router", "websocket_router", "reports_router", "doctor_router"]
