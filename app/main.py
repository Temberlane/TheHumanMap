"""Main FastAPI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import places, providers, public, sms, voice

# Create FastAPI app
app = FastAPI(
    title="The Human Map Ottawa Pilot",
    description="Production scaffold for The Human Map Ottawa Pilot",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(public.router, tags=["public"])
app.include_router(sms.router, tags=["sms"])
app.include_router(voice.router, tags=["voice"])
app.include_router(providers.router, tags=["providers"])
app.include_router(places.router, tags=["places"])


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint."""
    return {
        "name": "The Human Map Ottawa Pilot",
        "version": "0.1.0",
        "status": "running",
    }
