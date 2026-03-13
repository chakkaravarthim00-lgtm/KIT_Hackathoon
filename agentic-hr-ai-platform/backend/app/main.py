"""
FastAPI Application Entry Point
Agentic HR AI Platform
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.database.db import init_db
from app.api.chatbot_api import router as chatbot_router
from app.api.employee_api import router as employee_router
from app.api.leave_api import router as leave_router
from app.api.onboarding_api import router as onboarding_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("🚀 Starting Agentic HR AI Platform...")
    try:
        await init_db()
        logger.info("✅ Database initialized.")
    except Exception as e:
        logger.warning(f"⚠️ Database initialization failed (this is ok for demo mode): {e}")
    yield
    logger.info("🛑 Shutting down HR AI Platform...")


app = FastAPI(
    title="Agentic HR AI Platform",
    description="AI-powered HR automation platform with autonomous agents for onboarding, leave management, and HR query resolution.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(chatbot_router,    prefix="/api/chatbot",    tags=["AI Chatbot"])
app.include_router(employee_router,   prefix="/api/employees",  tags=["Employees"])
app.include_router(leave_router,      prefix="/api/leave",      tags=["Leave Management"])
app.include_router(onboarding_router, prefix="/api/onboarding", tags=["Onboarding"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "message": "Agentic HR AI Platform is running 🤖",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy", "env": settings.app_env}
