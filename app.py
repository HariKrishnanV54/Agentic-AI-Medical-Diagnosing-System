"""
Doctor Assistant System – FastAPI application entry point.

Module layout:
  config         – settings from environment
  core           – LLM client, WebSocket manager, logging
  agents         – symptom/lab/scan/diagnostic/medication agents, vision
  services       – storage (JSON files), report aggregation
  api.routes     – pages, websocket, reports, doctor
  templates      – HTML (index, doctor, doctor_review, my_medication)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from config import CORS_ORIGINS, SECRET_KEY
from core.logging_config import setup_logging
from api.routes import pages_router, websocket_router, reports_router, doctor_router

setup_logging()

app = FastAPI(
    title="Doctor Assistant System",
    description="Symptom chat, lab/scan analysis, doctor review and medication.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY)

app.include_router(pages_router)
app.include_router(websocket_router)
app.include_router(reports_router)
app.include_router(doctor_router)