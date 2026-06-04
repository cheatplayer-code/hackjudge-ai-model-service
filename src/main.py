"""FastAPI application entry point."""

from fastapi import FastAPI
from src.api.routes import router

app = FastAPI(
    title="HackJudge AI Model Service",
    description="Backend service for analyzing hackathon project ideas with deterministic baseline scoring",
    version="hackathon-v1"
)

# Include API routes
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint with basic service info."""
    return {
        "service": "hackjudge-ai-model-service",
        "version": "hackathon-v1",
        "docs": "/docs",
        "health": "/health"
    }
